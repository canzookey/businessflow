from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.api.deps import require_admin
from app.crud import user as user_crud
from app.database import get_db
from app.models.user import User
from app.schemas.user import UserCreate, UserOut, UserUpdate

router = APIRouter()


@router.get("", response_model=list[UserOut])
def list_users(
    skip: int = 0,
    limit: int = 100,
    db: Session = Depends(get_db),
    _: User = Depends(require_admin),
):
    return user_crud.get_all(db, skip=skip, limit=limit)


@router.post("", response_model=UserOut, status_code=201)
def create_user(
    obj_in: UserCreate,
    db: Session = Depends(get_db),
    _: User = Depends(require_admin),
):
    if user_crud.get_by_username(db, obj_in.username):
        raise HTTPException(status_code=400, detail="このユーザー名は既に使用されています")
    return user_crud.create(db, obj_in)


@router.get("/{user_id}", response_model=UserOut)
def get_user(user_id: int, db: Session = Depends(get_db), _: User = Depends(require_admin)):
    user = user_crud.get_by_id(db, user_id)
    if not user:
        raise HTTPException(status_code=404, detail="ユーザーが見つかりません")
    return user


@router.put("/{user_id}", response_model=UserOut)
def update_user(
    user_id: int,
    obj_in: UserUpdate,
    db: Session = Depends(get_db),
    _: User = Depends(require_admin),
):
    user = user_crud.get_by_id(db, user_id)
    if not user:
        raise HTTPException(status_code=404, detail="ユーザーが見つかりません")
    return user_crud.update(db, user, obj_in)
