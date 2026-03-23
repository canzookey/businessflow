from sqlalchemy import or_, select
from sqlalchemy.orm import Session

from app.models.customer import Customer
from app.schemas.customer import CustomerCreate, CustomerUpdate


def get_by_id(db: Session, customer_id: int) -> Customer | None:
    return db.scalars(
        select(Customer).where(Customer.id == customer_id, Customer.deleted_at.is_(None))
    ).first()


def get_all(db: Session, skip: int = 0, limit: int = 100, q: str | None = None) -> list[Customer]:
    stmt = select(Customer).where(Customer.deleted_at.is_(None))
    if q:
        stmt = stmt.where(
            or_(Customer.name.ilike(f"%{q}%"), Customer.code.ilike(f"%{q}%"))
        )
    return list(db.scalars(stmt.order_by(Customer.code).offset(skip).limit(limit)).all())


def count(db: Session, q: str | None = None) -> int:
    stmt = select(Customer).where(Customer.deleted_at.is_(None))
    if q:
        stmt = stmt.where(
            or_(Customer.name.ilike(f"%{q}%"), Customer.code.ilike(f"%{q}%"))
        )
    return len(db.scalars(stmt).all())


def create(db: Session, obj_in: CustomerCreate, created_by: int) -> Customer:
    customer = Customer(**obj_in.model_dump(), created_by=created_by)
    db.add(customer)
    db.commit()
    db.refresh(customer)
    return customer


def update(db: Session, customer: Customer, obj_in: CustomerUpdate) -> Customer:
    for field, value in obj_in.model_dump(exclude_unset=True).items():
        setattr(customer, field, value)
    db.commit()
    db.refresh(customer)
    return customer
