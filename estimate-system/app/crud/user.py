from sqlalchemy import select
from sqlalchemy.orm import Session

from app.core.security import get_password_hash, verify_password
from app.models.user import User
from app.schemas.user import UserCreate, UserUpdate


def get_by_id(db: Session, user_id: int) -> User | None:
    return db.get(User, user_id)


def get_by_username(db: Session, username: str) -> User | None:
    return db.scalars(select(User).where(User.username == username)).first()


def get_all(db: Session, skip: int = 0, limit: int = 100) -> list[User]:
    return list(
        db.scalars(
            select(User).where(User.deleted_at.is_(None)).offset(skip).limit(limit)
        ).all()
    )


def create(db: Session, obj_in: UserCreate) -> User:
    user = User(
        username=obj_in.username,
        email=obj_in.email,
        password_hash=get_password_hash(obj_in.password),
        role=obj_in.role,
        full_name=obj_in.full_name,
        department=obj_in.department,
    )
    db.add(user)
    db.commit()
    db.refresh(user)
    return user


def update(db: Session, user: User, obj_in: UserUpdate) -> User:
    for field, value in obj_in.model_dump(exclude_unset=True).items():
        setattr(user, field, value)
    db.commit()
    db.refresh(user)
    return user


def authenticate(db: Session, username: str, password: str) -> User | None:
    user = get_by_username(db, username)
    if not user or not verify_password(password, user.password_hash):
        return None
    return user
