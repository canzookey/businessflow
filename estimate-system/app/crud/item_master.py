from sqlalchemy import or_, select
from sqlalchemy.orm import Session

from app.models.item_master import ItemMaster
from app.schemas.item_master import ItemMasterCreate, ItemMasterUpdate


def get_by_id(db: Session, master_id: int) -> ItemMaster | None:
    return db.scalars(
        select(ItemMaster).where(ItemMaster.id == master_id, ItemMaster.deleted_at.is_(None))
    ).first()


def get_all(
    db: Session,
    skip: int = 0,
    limit: int = 100,
    category: str | None = None,
    q: str | None = None,
) -> list[ItemMaster]:
    stmt = select(ItemMaster).where(ItemMaster.deleted_at.is_(None), ItemMaster.is_active.is_(True))
    if category:
        stmt = stmt.where(ItemMaster.category == category)
    if q:
        stmt = stmt.where(
            or_(ItemMaster.name.ilike(f"%{q}%"), ItemMaster.code.ilike(f"%{q}%"))
        )
    return list(db.scalars(stmt.order_by(ItemMaster.category, ItemMaster.code).offset(skip).limit(limit)).all())


def create(db: Session, obj_in: ItemMasterCreate, created_by: int) -> ItemMaster:
    master = ItemMaster(**obj_in.model_dump(), created_by=created_by)
    db.add(master)
    db.commit()
    db.refresh(master)
    return master


def update(db: Session, master: ItemMaster, obj_in: ItemMasterUpdate) -> ItemMaster:
    for field, value in obj_in.model_dump(exclude_unset=True).items():
        setattr(master, field, value)
    db.commit()
    db.refresh(master)
    return master
