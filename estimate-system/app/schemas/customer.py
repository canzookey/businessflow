from pydantic import BaseModel


class CustomerBase(BaseModel):
    code: str
    name: str
    name_kana: str | None = None
    postal_code: str | None = None
    address: str | None = None
    phone: str | None = None
    email: str | None = None
    contact_person: str | None = None
    payment_terms: int | None = 30
    notes: str | None = None


class CustomerCreate(CustomerBase):
    pass


class CustomerUpdate(BaseModel):
    name: str | None = None
    name_kana: str | None = None
    postal_code: str | None = None
    address: str | None = None
    phone: str | None = None
    email: str | None = None
    contact_person: str | None = None
    payment_terms: int | None = None
    notes: str | None = None


class CustomerOut(CustomerBase):
    id: int
    is_active: bool

    class Config:
        from_attributes = True
