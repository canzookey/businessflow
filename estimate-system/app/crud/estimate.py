from datetime import date, datetime
from decimal import Decimal

from sqlalchemy import func, select
from sqlalchemy.orm import Session, joinedload

from app.models.customer import Customer
from app.models.estimate import Estimate
from app.models.estimate_item import EstimateItem
from app.models.project import Project
from app.models.user import User
from app.schemas.estimate import EstimateCreate, EstimateUpdate


def _generate_estimate_no(db: Session) -> str:
    today = date.today()
    prefix = f"EST-{today.strftime('%Y%m%d')}"
    count = db.scalar(
        select(func.count(Estimate.id)).where(Estimate.estimate_no.like(f"{prefix}%"))
    )
    return f"{prefix}-{(count or 0) + 1:03d}"


def _calc_amounts(items: list, tax_rate: Decimal) -> tuple[Decimal, Decimal, Decimal]:
    subtotal = sum(item.amount for item in items)
    tax = (subtotal * tax_rate / Decimal("100")).quantize(Decimal("1"))
    return subtotal, tax, subtotal + tax


def get_by_id(db: Session, estimate_id: int) -> Estimate | None:
    return db.scalars(
        select(Estimate)
        .options(joinedload(Estimate.items), joinedload(Estimate.project).joinedload(Project.customer), joinedload(Estimate.creator))
        .where(Estimate.id == estimate_id, Estimate.deleted_at.is_(None))
    ).unique().first()


def get_all(
    db: Session,
    skip: int = 0,
    limit: int = 20,
    status: str | None = None,
    project_id: int | None = None,
    q: str | None = None,
    created_by: int | None = None,
) -> list[Estimate]:
    stmt = (
        select(Estimate)
        .options(joinedload(Estimate.project).joinedload(Project.customer), joinedload(Estimate.creator))
        .where(Estimate.deleted_at.is_(None))
    )
    if status:
        stmt = stmt.where(Estimate.status == status)
    if project_id:
        stmt = stmt.where(Estimate.project_id == project_id)
    if q:
        stmt = stmt.where(Estimate.title.ilike(f"%{q}%"))
    if created_by:
        stmt = stmt.where(Estimate.created_by == created_by)
    return list(
        db.scalars(
            stmt.order_by(Estimate.estimate_date.desc(), Estimate.id.desc())
            .offset(skip)
            .limit(limit)
        ).unique().all()
    )


def count(
    db: Session,
    status: str | None = None,
    project_id: int | None = None,
    q: str | None = None,
    created_by: int | None = None,
) -> int:
    stmt = select(func.count(Estimate.id)).where(Estimate.deleted_at.is_(None))
    if status:
        stmt = stmt.where(Estimate.status == status)
    if project_id:
        stmt = stmt.where(Estimate.project_id == project_id)
    if q:
        stmt = stmt.where(Estimate.title.ilike(f"%{q}%"))
    if created_by:
        stmt = stmt.where(Estimate.created_by == created_by)
    return db.scalar(stmt) or 0


def create(db: Session, obj_in: EstimateCreate, created_by: int) -> Estimate:
    estimate_no = _generate_estimate_no(db)
    estimate = Estimate(
        estimate_no=estimate_no,
        project_id=obj_in.project_id,
        estimate_date=obj_in.estimate_date,
        valid_until=obj_in.valid_until,
        delivery_date=obj_in.delivery_date,
        title=obj_in.title,
        description=obj_in.description,
        tax_rate=obj_in.tax_rate,
        notes=obj_in.notes,
        internal_notes=obj_in.internal_notes,
        created_by=created_by,
    )
    db.add(estimate)
    db.flush()

    for item_data in obj_in.items:
        item = EstimateItem(estimate_id=estimate.id, **item_data.model_dump())
        db.add(item)

    db.flush()
    subtotal, tax, total = _calc_amounts(estimate.items, estimate.tax_rate)
    estimate.subtotal_amount = subtotal
    estimate.tax_amount = tax
    estimate.total_amount = total

    db.commit()
    db.refresh(estimate)
    return estimate


def update(db: Session, estimate: Estimate, obj_in: EstimateUpdate) -> Estimate:
    update_data = obj_in.model_dump(exclude_unset=True, exclude={"items"})
    for field, value in update_data.items():
        setattr(estimate, field, value)

    if obj_in.items is not None:
        for item in estimate.items:
            db.delete(item)
        db.flush()
        for item_data in obj_in.items:
            item = EstimateItem(estimate_id=estimate.id, **item_data.model_dump())
            db.add(item)
        db.flush()

    subtotal, tax, total = _calc_amounts(estimate.items, estimate.tax_rate)
    estimate.subtotal_amount = subtotal
    estimate.tax_amount = tax
    estimate.total_amount = total

    db.commit()
    db.refresh(estimate)
    return estimate


def soft_delete(db: Session, estimate: Estimate) -> None:
    estimate.deleted_at = datetime.utcnow()
    db.commit()


def duplicate(db: Session, source: Estimate, created_by: int) -> Estimate:
    estimate_no = _generate_estimate_no(db)
    new_estimate = Estimate(
        estimate_no=estimate_no,
        project_id=source.project_id,
        version=1,
        parent_estimate_id=source.id,
        estimate_date=date.today(),
        valid_until=source.valid_until,
        delivery_date=source.delivery_date,
        title=f"{source.title}（複製）",
        description=source.description,
        tax_rate=source.tax_rate,
        notes=source.notes,
        internal_notes=source.internal_notes,
        created_by=created_by,
    )
    db.add(new_estimate)
    db.flush()

    for src_item in source.items:
        item = EstimateItem(
            estimate_id=new_estimate.id,
            item_no=src_item.item_no,
            item_type=src_item.item_type,
            item_master_id=src_item.item_master_id,
            description=src_item.description,
            specification=src_item.specification,
            quantity=src_item.quantity,
            unit=src_item.unit,
            unit_price=src_item.unit_price,
            amount=src_item.amount,
            notes=src_item.notes,
        )
        db.add(item)

    db.flush()
    subtotal, tax, total = _calc_amounts(new_estimate.items, new_estimate.tax_rate)
    new_estimate.subtotal_amount = subtotal
    new_estimate.tax_amount = tax
    new_estimate.total_amount = total

    db.commit()
    db.refresh(new_estimate)
    return new_estimate
