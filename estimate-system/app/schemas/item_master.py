from decimal import Decimal

from pydantic import BaseModel


class ItemMasterBase(BaseModel):
    category: str
    code: str
    name: str
    description: str | None = None
    unit: str | None = None
    standard_price: Decimal | None = None


class ItemMasterCreate(ItemMasterBase):
    pass


class ItemMasterUpdate(BaseModel):
    name: str | None = None
    description: str | None = None
    unit: str | None = None
    standard_price: Decimal | None = None
    is_active: bool | None = None


class ItemMasterOut(ItemMasterBase):
    id: int
    is_active: bool

    class Config:
        from_attributes = True
