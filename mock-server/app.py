"""Flask mock server exposing customer data endpoints."""

from __future__ import annotations

import json
import logging
from pathlib import Path
from typing import Any

from flask import Flask, jsonify, request

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

app = Flask(__name__)

DATA_PATH = Path(__file__).parent / "data" / "customers.json"


def load_customers() -> list[dict[str, Any]]:
    """Load customer records from local JSON data source."""
    with DATA_PATH.open("r", encoding="utf-8") as file:
        return json.load(file)


CUSTOMERS = load_customers()


@app.get("/api/health")
def health() -> tuple[dict[str, str], int]:
    """Return service health state."""
    return {"status": "healthy", "service": "mock-server"}, 200


@app.get("/api/customers")
def list_customers() -> tuple[Any, int]:
    """Return paginated customers list."""
    page = max(request.args.get("page", default=1, type=int), 1)
    limit = max(request.args.get("limit", default=10, type=int), 1)

    start = (page - 1) * limit
    end = start + limit
    page_items = CUSTOMERS[start:end]

    return (
        jsonify(
            {
                "data": page_items,
                "total": len(CUSTOMERS),
                "page": page,
                "limit": limit,
            }
        ),
        200,
    )


@app.get("/api/customers/<customer_id>")
def get_customer(customer_id: str) -> tuple[Any, int]:
    """Return one customer by identifier."""
    customer = next(
        (item for item in CUSTOMERS if item.get("customer_id") == customer_id),
        None,
    )
    if customer is None:
        return jsonify({"error": "Customer not found", "customer_id": customer_id}), 404

    return jsonify(customer), 200


if __name__ == "__main__":
    logger.info("Starting mock server with %s customers", len(CUSTOMERS))
    app.run(host="0.0.0.0", port=5000)
