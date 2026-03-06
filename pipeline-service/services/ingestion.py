"""Ingestion service — fetches customer data from Flask and loads into PostgreSQL via dlt."""

from __future__ import annotations

import logging
import math
import os
from typing import Any

import dlt
import requests

logger = logging.getLogger(__name__)

FLASK_BASE_URL = os.getenv("FLASK_BASE_URL", "http://localhost:5000")
DATABASE_URL = os.getenv(
    "DATABASE_URL",
    "postgresql://postgres:password@localhost:5432/customer_db",
)
PAGE_SIZE = 10


def fetch_all_customers() -> list[dict[str, Any]]:
    """Fetch every customer from the Flask mock server using pagination."""
    url = f"{FLASK_BASE_URL}/api/customers"
    first_page = requests.get(url, params={"page": 1, "limit": PAGE_SIZE}, timeout=10)
    first_page.raise_for_status()
    payload = first_page.json()

    total = payload["total"]
    all_customers: list[dict[str, Any]] = list(payload["data"])
    total_pages = math.ceil(total / PAGE_SIZE)

    for page in range(2, total_pages + 1):
        resp = requests.get(url, params={"page": page, "limit": PAGE_SIZE}, timeout=10)
        resp.raise_for_status()
        all_customers.extend(resp.json()["data"])

    logger.info("Fetched %d customers from mock server", len(all_customers))
    return all_customers


def ingest_customers() -> int:
    """Fetch customers from Flask and upsert them into PostgreSQL using dlt.

    Returns the number of records processed.
    """
    customers = fetch_all_customers()

    @dlt.resource(
        name="customers",
        primary_key="customer_id",
        write_disposition="merge",
    )
    def customers_resource():
        """Yield the customer records for dlt ingestion."""
        yield customers

    pipeline = dlt.pipeline(
        pipeline_name="customer_pipeline",
        destination=dlt.destinations.postgres(DATABASE_URL),
        dataset_name="public",
    )

    load_info = pipeline.run(customers_resource())
    logger.info("dlt load complete: %s", load_info)

    return len(customers)
