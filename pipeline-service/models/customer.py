"""Customer ORM model and Pydantic response schema."""

from __future__ import annotations

from datetime import date, datetime
from decimal import Decimal

from pydantic import BaseModel
from sqlalchemy import DATE, DECIMAL, TIMESTAMP, TEXT, VARCHAR, Column

from database import Base


class Customer(Base):
    """SQLAlchemy ORM model for the customers table."""

    __tablename__ = "customers"

    customer_id = Column(VARCHAR(50), primary_key=True, index=True)
    first_name = Column(VARCHAR(100), nullable=False)
    last_name = Column(VARCHAR(100), nullable=False)
    email = Column(VARCHAR(255), nullable=False)
    phone = Column(VARCHAR(20))
    address = Column(TEXT)
    date_of_birth = Column(DATE)
    account_balance = Column(DECIMAL(15, 2))
    created_at = Column(TIMESTAMP)


class CustomerResponse(BaseModel):
    """Pydantic schema for customer API responses."""

    customer_id: str
    first_name: str
    last_name: str
    email: str
    phone: str | None = None
    address: str | None = None
    date_of_birth: date | None = None
    account_balance: Decimal | None = None
    created_at: datetime | None = None

    model_config = {"from_attributes": True}
