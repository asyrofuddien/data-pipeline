# Customer Data Pipeline — Backend Assessment

A 3-service Docker data pipeline that fetches customer data from a Flask mock
server, ingests it into PostgreSQL via **dlt**, and exposes query endpoints
through a FastAPI service.

## Architecture

```
┌─────────────────────┐      JSON       ┌──────────────────────┐
│  Flask Mock Server   │ ◄──────────────►│  FastAPI Pipeline    │
│  (port 5000)         │   /api/customers│  (port 8000)         │
└─────────────────────┘                  └──────────┬───────────┘
                                                    │ dlt upsert
                                                    ▼
                                         ┌──────────────────────┐
                                         │   PostgreSQL 15       │
                                         │   (port 5432)         │
                                         └──────────────────────┘
```

## Prerequisites

- Docker & Docker Compose v2+
- `curl` (for testing)

## Quick Start

```bash
# Build and start all services
docker-compose up -d --build

# Wait for all services to become healthy
docker-compose ps

# Trigger data ingestion (Flask → PostgreSQL)
curl -X POST http://localhost:8000/api/ingest
```

## API Endpoints

### Flask Mock Server (port 5000)

| Method | Endpoint                      | Description              |
|--------|-------------------------------|--------------------------|
| GET    | `/api/health`                 | Health check             |
| GET    | `/api/customers?page=&limit=` | Paginated customer list  |
| GET    | `/api/customers/<customer_id>`| Single customer or 404   |

### FastAPI Pipeline Service (port 8000)

| Method | Endpoint                       | Description                     |
|--------|--------------------------------|---------------------------------|
| GET    | `/api/health`                  | Health check + DB status        |
| POST   | `/api/ingest`                  | Ingest data from Flask into DB  |
| GET    | `/api/customers?page=&limit=`  | Paginated customers from DB     |
| GET    | `/api/customers/{customer_id}` | Single customer or 404          |

## Test Commands

```bash
# 1. Flask health
curl http://localhost:5000/api/health

# 2. Flask paginated customers
curl "http://localhost:5000/api/customers?page=1&limit=5"

# 3. Flask single customer
curl http://localhost:5000/api/customers/CUST-001

# 4. Flask 404
curl http://localhost:5000/api/customers/INVALID-999

# 5. Trigger ingestion
curl -X POST http://localhost:8000/api/ingest

# 6. FastAPI paginated customers
curl "http://localhost:8000/api/customers?page=1&limit=5"

# 7. FastAPI single customer
curl http://localhost:8000/api/customers/CUST-001

# 8. Idempotency check — run ingest again, count should stay the same
curl -X POST http://localhost:8000/api/ingest
curl "http://localhost:8000/api/customers?page=1&limit=100"
```

## Project Structure

```
data-pipeline/
├── docker-compose.yml
├── README.md
├── mock-server/
│   ├── app.py                # Flask application
│   ├── Dockerfile
│   ├── requirements.txt
│   └── data/
│       └── customers.json    # 22 sample customers
└── pipeline-service/
    ├── main.py               # FastAPI application
    ├── database.py           # SQLAlchemy engine & session
    ├── Dockerfile
    ├── requirements.txt
    ├── models/
    │   ├── __init__.py
    │   └── customer.py       # ORM model + Pydantic schema
    └── services/
        ├── __init__.py
        └── ingestion.py      # dlt-powered data ingestion
```

## Environment Variables

| Variable         | Default                                                   | Used By          |
|------------------|-----------------------------------------------------------|------------------|
| `DATABASE_URL`   | `postgresql://postgres:password@postgres:5432/customer_db`| pipeline-service |
| `FLASK_BASE_URL` | `http://mock-server:5000`                                 | pipeline-service |
| `POSTGRES_USER`  | `postgres`                                                | postgres         |
| `POSTGRES_PASSWORD` | `password`                                             | postgres         |
| `POSTGRES_DB`    | `customer_db`                                             | postgres         |

## Troubleshooting

| Problem                          | Solution                                              |
|----------------------------------|-------------------------------------------------------|
| Port 5000/8000 already in use    | `lsof -i :5000` then kill the process, or change port |
| Database connection refused      | `docker-compose ps` — ensure postgres is healthy      |
| Ingestion returns 500            | Check logs: `docker-compose logs pipeline-service`    |
| Mock server unreachable          | Check logs: `docker-compose logs mock-server`         |
| Stale images after code changes  | `docker-compose up -d --build --force-recreate`       |
| Need a clean slate               | `docker-compose down -v && docker-compose up -d --build` |
