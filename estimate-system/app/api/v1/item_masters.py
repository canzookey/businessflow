from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.api.deps import get_current_user
from app.crud import item_master as master_crud
from app.database import get_db
from app.models.user import User
from app.schemas.item_master import ItemMasterCreate, ItemMasterOut, ItemMasterUpdate

router = APIRouter()


@router.get("", response_model=list[ItemMasterOut])
def list_masters(
    skip: int = 0,
    limit: int = 100,
    category: str | None = None,
    q: str | None = None,
    db: Session = Depends(get_db),
    _: User = Depends(get_current_user),
):
    return master_crud.get_all(db, skip=skip, limit=limit, category=category, q=q)


@router.post("", response_model=ItemMasterOut, status_code=201)
def create_master(
    obj_in: ItemMasterCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    return master_crud.create(db, obj_in, created_by=current_user.id)


@router.get("/{master_id}", response_model=ItemMasterOut)
def get_master(
    master_id: int,
    db: Session = Depends(get_db),
    _: User = Depends(get_current_user),
):
    master = master_crud.get_by_id(db, master_id)
    if not master:
        raise HTTPException(status_code=404, detail="積算項目が見つかりません")
    return master


@router.put("/{master_id}", response_model=ItemMasterOut)
def update_master(
    master_id: int,
    obj_in: ItemMasterUpdate,
    db: Session = Depends(get_db),
    _: User = Depends(get_current_user),
):
    master = master_crud.get_by_id(db, master_id)
    if not master:
        raise HTTPException(status_code=404, detail="積算項目が見つかりません")
    return master_crud.update(db, master, obj_in)
