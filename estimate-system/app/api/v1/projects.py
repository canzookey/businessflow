from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.api.deps import get_current_user
from app.crud import project as project_crud
from app.database import get_db
from app.models.user import User
from app.schemas.project import ProjectCreate, ProjectOut, ProjectUpdate

router = APIRouter()


@router.get("", response_model=list[ProjectOut])
def list_projects(
    skip: int = 0,
    limit: int = 100,
    customer_id: int | None = None,
    status: str | None = None,
    db: Session = Depends(get_db),
    _: User = Depends(get_current_user),
):
    return project_crud.get_all(db, skip=skip, limit=limit, customer_id=customer_id, status=status)


@router.post("", response_model=ProjectOut, status_code=201)
def create_project(
    obj_in: ProjectCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    return project_crud.create(db, obj_in, created_by=current_user.id)


@router.get("/{project_id}", response_model=ProjectOut)
def get_project(
    project_id: int,
    db: Session = Depends(get_db),
    _: User = Depends(get_current_user),
):
    project = project_crud.get_by_id(db, project_id)
    if not project:
        raise HTTPException(status_code=404, detail="案件が見つかりません")
    return project


@router.put("/{project_id}", response_model=ProjectOut)
def update_project(
    project_id: int,
    obj_in: ProjectUpdate,
    db: Session = Depends(get_db),
    _: User = Depends(get_current_user),
):
    project = project_crud.get_by_id(db, project_id)
    if not project:
        raise HTTPException(status_code=404, detail="案件が見つかりません")
    return project_crud.update(db, project, obj_in)
