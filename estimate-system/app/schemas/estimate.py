from datetime import date
from decimal import Decimal

from pydantic import BaseModel


class EstimateItemBase(BaseModel):
    item_no: int
    item_type: str
    item_master_id: int | None = None
    description: str
    specification: str | None = None
    quantity: Decimal = Decimal("1")
    unit: str | None = None
    unit_price: Decimal
    amount: Decimal
    notes: str | None = None


class EstimateItemCreate(EstimateItemBase):
    pass


class EstimateItemOut(EstimateItemBase):
    id: int

    class Config:
        from_attributes = True


class EstimateBase(BaseModel):
    project_id: int
    estimate_date: date
    valid_until: date | None = None
    delivery_date: date | None = None
    title: str
    description: str | None = None
    tax_rate: Decimal = Decimal("10.00")
    notes: str | None = None
    internal_notes: str | None = None


class EstimateCreate(EstimateBase):
    items: list[EstimateItemCreate] = []


class EstimateUpdate(BaseModel):
    title: str | None = None
    description: str | None = None
    estimate_date: date | None = None
    valid_until: date | None = None
    delivery_date: date | None = None
    tax_rate: Decimal | None = None
    notes: str | None = None
    internal_notes: str | None = None
    items: list[EstimateItemCreate] | None = None


class EstimateOut(EstimateBase):
    id: int
    estimate_no: str
    version: int
    parent_estimate_id: int | None = None
    subtotal_amount: Decimal
    tax_amount: Decimal
    total_amount: Decimal
    status: str
    created_by: int
    items: list[EstimateItemOut] = []
    project_name: str | None = None
    customer_name: str | None = None
    creator_name: str | None = None

    class Config:
        from_attributes = True


class EstimateListOut(BaseModel):
    id: int
    estimate_no: str
    title: str
    project_name: str | None = None
    customer_name: str | None = None
    total_amount: Decimal
    status: str
    estimate_date: date
    creator_name: str | None = None

    class Config:
        from_attributes = True
