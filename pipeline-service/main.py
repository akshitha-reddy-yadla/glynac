from fastapi import FastAPI, HTTPException, Query
from sqlalchemy.orm import Session
from typing import List, Dict, Any
import requests
import os
import time


import database
from models.customer import Customer, CustomerResponse
from services import ingestion
from sqlalchemy import text
from sqlalchemy.exc import OperationalError


app = FastAPI()

MAX_RETRIES = 10
RETRY_DELAY = 3 

for i in range(MAX_RETRIES):
    try:
        database.Base.metadata.create_all(bind=database.engine) 
        print(f"Database tables created successfully after {i+1} attempt(s).")
        break
    except OperationalError as e:
        print(f"Attempt {i+1}/{MAX_RETRIES}: Database connection failed. Retrying in {RETRY_DELAY} seconds... Error: {e}")
        time.sleep(RETRY_DELAY)
    except Exception as e:
        print(f"An unexpected error occurred during database table creation: {e}")
        raise 
else:
    print(f"Failed to connect to database and create tables after {MAX_RETRIES} retries.")
    raise RuntimeError("Could not connect to database to create tables.")

FLASK_APP_URL = os.getenv("FLASK_APP_URL", "http://mock-server:5000")

@app.post("/api/ingest", summary="Ingest customer data from Flask mock server into PostgreSQL")
async def ingest_customers():
    db = database.SessionLocal()
    try:
        records_processed = await ingestion.ingest_data_from_flask(db, FLASK_APP_URL)
        return {"status": "success", "records_processed": records_processed}
    finally:
        db.close()

@app.get("/api/customers", response_model=List[CustomerResponse], summary="Get paginated list of customers from PostgreSQL")
async def get_customers(page: int = Query(1, ge=1), limit: int = Query(10, ge=1, le=100)):
    db = database.SessionLocal()
    try:
        skip = (page - 1) * limit
        customers = db.query(Customer).offset(skip).limit(limit).all()
        total_customers = db.query(Customer).count()
        return [CustomerResponse.model_validate(customer) for customer in customers]
    finally:
        db.close()

@app.get("/api/customers/{customer_id}", response_model=CustomerResponse, summary="Get a single customer by ID from PostgreSQL")
async def get_customer(customer_id: str):
    db = database.SessionLocal()
    try:
        customer = db.query(Customer).filter(Customer.customer_id == customer_id).first() 
        if not customer:
            raise HTTPException(status_code=404, detail="Customer not found")
        return CustomerResponse.model_validate(customer)
    finally:
        db.close()

@app.get("/api/health", summary="Health check endpoint for pipeline service")
async def health_check():
    try:
        db = database.SessionLocal()
        db.execute(text("SELECT 1"))
        db.close()
        return {"status": "healthy", "database_connection": "successful"}
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Database connection failed: {e}")
