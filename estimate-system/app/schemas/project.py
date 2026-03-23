from datetime import date

from pydantic import BaseModel


class ProjectBase(BaseModel):
    customer_id: int
    code: str
    name: str
    description: str | None = None
    start_date: date | None = None
    end_date: date | None = None
    status: str = "active"
    sales_person_id: int | None = None
    notes: str | None = None


class ProjectCreate(ProjectBase):
    pass


class ProjectUpdate(BaseModel):
    name: str | None = None
    description: str | None = None
    start_date: date | None = None
    end_date: date | None = None
    status: str | None = None
    sales_person_id: int | None = None
    notes: str | None = None


class ProjectOut(ProjectBase):
    id: int
    customer_name: str | None = None

    class Config:
        from_attributes = True
