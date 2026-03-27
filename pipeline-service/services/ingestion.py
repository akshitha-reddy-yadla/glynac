import requests
from sqlalchemy.orm import Session
from sqlalchemy import text
from models.customer import Customer
import dlt
from dlt.destinations import postgres
from datetime import datetime, date
from decimal import Decimal
import os

async def fetch_customers_from_flask(flask_app_url: str):
    all_customers = []
    page = 1
    limit = 10 
    print(f"Fetching customers from Flask app at {flask_app_url}...")
    while True:
        response = requests.get(f"{flask_app_url}/api/customers", params={"page": page, "limit": limit})
        response.raise_for_status()
        data = response.json()
        customers = data.get("data", [])
        all_customers.extend(customers)

        print(f"Fetched {len(customers)} customers from page {page}")
        total = data.get("total", 0)
        if len(all_customers) >= total:
            break
        page += 1
    return all_customers

def normalize_customer_data(customer_data: dict) -> dict:
    """Normalizes data types for dlt to handle correctly."""
    for key, value in customer_data.items():
        print(f"Normalizing key: {key}, value: {value}, type: {type(value)}")
        if key == "date_of_birth" and isinstance(value, str):
            try:
                customer_data[key] = date.fromisoformat(value)
            except ValueError:
                customer_data[key] = None
        elif key == "created_at" and isinstance(value, str):
            try:
                customer_data[key] = datetime.fromisoformat(value.replace('Z', '+00:00'))
            except ValueError:
                customer_data[key] = None 
        elif key == "account_balance" and isinstance(value, (str, float)):
            try:
                customer_data[key] = Decimal(str(value))
            except Exception:
                customer_data[key] = Decimal('0.00') 

    return customer_data

async def ingest_data_from_flask(db: Session, flask_app_url: str):
    customers_data = await fetch_customers_from_flask(flask_app_url)
    records_processed = 0

    pipeline = dlt.pipeline(
        pipeline_name="customer_ingestion",
        destination=postgres(credentials=os.getenv("DATABASE_URL")),
        dataset_name="public" 
    )

    normalized_customers = [normalize_customer_data(customer) for customer in customers_data]
    print(f"Total normalized customers: {len(normalized_customers)}")

    info = pipeline.run(
        normalized_customers,
        table_name="customers",
        write_disposition="merge",
        primary_key="customer_id"
    )
    print(info) 

    records_processed = len(normalized_customers)
    return records_processed
