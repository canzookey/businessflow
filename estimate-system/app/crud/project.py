from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models.project import Project
from app.schemas.project import ProjectCreate, ProjectUpdate


def get_by_id(db: Session, project_id: int) -> Project | None:
    return db.scalars(
        select(Project).where(Project.id == project_id, Project.deleted_at.is_(None))
    ).first()


def get_all(
    db: Session,
    skip: int = 0,
    limit: int = 100,
    customer_id: int | None = None,
    status: str | None = None,
) -> list[Project]:
    stmt = select(Project).where(Project.deleted_at.is_(None))
    if customer_id:
        stmt = stmt.where(Project.customer_id == customer_id)
    if status:
        stmt = stmt.where(Project.status == status)
    return list(db.scalars(stmt.order_by(Project.code).offset(skip).limit(limit)).all())


def create(db: Session, obj_in: ProjectCreate, created_by: int) -> Project:
    project = Project(**obj_in.model_dump(), created_by=created_by)
    db.add(project)
    db.commit()
    db.refresh(project)
    return project


def update(db: Session, project: Project, obj_in: ProjectUpdate) -> Project:
    for field, value in obj_in.model_dump(exclude_unset=True).items():
        setattr(project, field, value)
    db.commit()
    db.refresh(project)
    return project
