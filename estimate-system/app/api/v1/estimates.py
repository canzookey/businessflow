from fastapi import APIRouter, Depends, HTTPException
from fastapi.responses import StreamingResponse
from sqlalchemy.orm import Session

from app.api.deps import get_current_user
from app.crud import estimate as estimate_crud
from app.database import get_db
from app.models.user import User
from app.schemas.estimate import EstimateCreate, EstimateOut, EstimateUpdate
from app.services.excel_service import generate_estimate_excel

router = APIRouter()


@router.get("")
def list_estimates(
    skip: int = 0,
    limit: int = 20,
    status: str | None = None,
    project_id: int | None = None,
    q: str | None = None,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    estimates = estimate_crud.get_all(
        db, skip=skip, limit=limit, status=status, project_id=project_id, q=q
    )
    total = estimate_crud.count(db, status=status, project_id=project_id, q=q)
    return {"items": estimates, "total": total, "skip": skip, "limit": limit}


@router.post("", status_code=201)
def create_estimate(
    obj_in: EstimateCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    return estimate_crud.create(db, obj_in, created_by=current_user.id)


@router.get("/{estimate_id}")
def get_estimate(
    estimate_id: int,
    db: Session = Depends(get_db),
    _: User = Depends(get_current_user),
):
    estimate = estimate_crud.get_by_id(db, estimate_id)
    if not estimate:
        raise HTTPException(status_code=404, detail="見積が見つかりません")
    return estimate


@router.put("/{estimate_id}")
def update_estimate(
    estimate_id: int,
    obj_in: EstimateUpdate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    estimate = estimate_crud.get_by_id(db, estimate_id)
    if not estimate:
        raise HTTPException(status_code=404, detail="見積が見つかりません")
    if estimate.status not in ("draft", "rejected"):
        raise HTTPException(status_code=400, detail="この見積は編集できません")
    return estimate_crud.update(db, estimate, obj_in)


@router.delete("/{estimate_id}")
def delete_estimate(
    estimate_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    estimate = estimate_crud.get_by_id(db, estimate_id)
    if not estimate:
        raise HTTPException(status_code=404, detail="見積が見つかりません")
    estimate_crud.soft_delete(db, estimate)
    return {"message": "見積を削除しました"}


@router.post("/{estimate_id}/duplicate")
def duplicate_estimate(
    estimate_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    source = estimate_crud.get_by_id(db, estimate_id)
    if not source:
        raise HTTPException(status_code=404, detail="見積が見つかりません")
    return estimate_crud.duplicate(db, source, created_by=current_user.id)


@router.get("/{estimate_id}/excel")
def download_excel(
    estimate_id: int,
    db: Session = Depends(get_db),
    _: User = Depends(get_current_user),
):
    estimate = estimate_crud.get_by_id(db, estimate_id)
    if not estimate:
        raise HTTPException(status_code=404, detail="見積が見つかりません")
    output = generate_estimate_excel(estimate)
    filename = f"{estimate.estimate_no}.xlsx"
    return StreamingResponse(
        output,
        media_type="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
        headers={"Content-Disposition": f'attachment; filename="{filename}"'},
    )
