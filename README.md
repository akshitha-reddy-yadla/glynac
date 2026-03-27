# Glynac Technical Assessment

This project is a simple data pipeline using Docker. It includes:

* A **Flask mock server** (serves customer data)
* A **FastAPI service** (ingests and stores data)
* A **PostgreSQL database** (stores the data)

---

## 🚀 How to Run

From the project root, run:

```bash
docker-compose up -d
```

This will start all services.

---

## 🧪 How to Test

### 1. Mock Server (Flask) – runs on port 5000

Get customers:

```bash
curl "http://localhost:5000/api/customers?page=1&limit=5"
```

Get a single customer:

```bash
curl "http://localhost:5000/api/customers/cust001"
```

Health check:

```bash
curl "http://localhost:5000/api/health"
```

---

### 2. Ingest Data (FastAPI → PostgreSQL)

This pulls all customer data from the Flask server and saves it to the database:

```bash
curl -X POST http://localhost:8000/api/ingest
```

---

### 3. FastAPI Endpoints – runs on port 8000

Get customers:

```bash
curl "http://localhost:8000/api/customers?page=1&limit=5"
```

Get a single customer:

```bash
curl "http://localhost:8000/api/customers/cust001"
```

Health check:

```bash
curl "http://localhost:8000/api/health"
```

---

## 🛑 Stop Everything

```bash
docker-compose down -v
```

---

## Notes

* Replace `cust001` with a valid customer ID from the dataset.
* Make sure to run the **ingest step** before querying FastAPI endpoints, otherwise the database will be empty.
