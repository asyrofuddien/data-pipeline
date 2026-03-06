"""FastAPI pipeline service — exposes ingestion and customer query endpoints."""

from __future__ import annotations

import logging
from contextlib import asynccontextmanager
from typing import Any

from fastapi import Depends, FastAPI, HTTPException, Query
from sqlalchemy import func
from sqlalchemy.orm import Session

from database import get_db
from models.customer import Customer, CustomerResponse
from services.ingestion import ingest_customers

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Application lifespan — dlt creates tables on first ingest."""
    logger.info("Pipeline service starting up")
    yield


app = FastAPI(title="Pipeline Service", lifespan=lifespan)


# ── Health ───────────────────────────────────────────────────────────────────

@app.get("/api/health")
def health(db: Session = Depends(get_db)) -> dict[str, str]:
    """Return service health including database connectivity."""
    try:
        db.execute(func.now())
        db_status = "connected"
    except Exception:
        db_status = "disconnected"

    return {"status": "healthy", "service": "pipeline-service", "database": db_status}


# ── Ingestion ────────────────────────────────────────────────────────────────

@app.post("/api/ingest")
def trigger_ingest() -> dict[str, Any]:
    """Fetch data from mock server and upsert into the database."""
    try:
        count = ingest_customers()
        return {"status": "success", "records_processed": count}
    except Exception as exc:
        logger.exception("Ingestion failed")
        raise HTTPException(status_code=500, detail=str(exc)) from exc


# ── Customer queries ─────────────────────────────────────────────────────────

@app.get("/api/customers")
def list_customers(
    page: int = Query(default=1, ge=1),
    limit: int = Query(default=10, ge=1),
    db: Session = Depends(get_db),
) -> dict[str, Any]:
    """Return paginated customer list from the database."""
    total = db.query(func.count(Customer.customer_id)).scalar() or 0
    offset = (page - 1) * limit
    rows = db.query(Customer).offset(offset).limit(limit).all()

    return {
        "data": [CustomerResponse.model_validate(r).model_dump(mode="json") for r in rows],
        "total": total,
        "page": page,
        "limit": limit,
    }


@app.get("/api/customers/{customer_id}")
def get_customer(customer_id: str, db: Session = Depends(get_db)) -> dict[str, Any]:
    """Return a single customer or 404."""
    row = db.query(Customer).filter(Customer.customer_id == customer_id).first()
    if row is None:
        raise HTTPException(status_code=404, detail="Customer not found")

    return CustomerResponse.model_validate(row).model_dump(mode="json")
