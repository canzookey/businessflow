from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.api.deps import get_current_user
from app.crud import approval as approval_crud
from app.crud import estimate as estimate_crud
from app.database import get_db
from app.models.user import User
from app.schemas.approval import ApprovalAction, ApprovalRequest

router = APIRouter()


@router.get("/pending")
def list_pending(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    return approval_crud.get_pending_by_approver(db, current_user.id)


@router.post("/estimates/{estimate_id}/submit")
def submit_for_approval(
    estimate_id: int,
    req: ApprovalRequest,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    estimate = estimate_crud.get_by_id(db, estimate_id)
    if not estimate:
        raise HTTPException(status_code=404, detail="見積が見つかりません")
    if estimate.status not in ("draft", "rejected"):
        raise HTTPException(status_code=400, detail="この見積は承認申請できません")
    return approval_crud.submit_for_approval(db, estimate, req.approver_id)


@router.post("/{approval_id}/approve")
def approve(
    approval_id: int,
    action: ApprovalAction,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    approval = approval_crud.get_by_id(db, approval_id)
    if not approval:
        raise HTTPException(status_code=404, detail="承認レコードが見つかりません")
    if approval.approver_id != current_user.id:
        raise HTTPException(status_code=403, detail="承認権限がありません")
    if approval.status != "pending":
        raise HTTPException(status_code=400, detail="この承認は既に処理済みです")
    return approval_crud.approve(db, approval, action.comment)


@router.post("/{approval_id}/reject")
def reject(
    approval_id: int,
    action: ApprovalAction,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    approval = approval_crud.get_by_id(db, approval_id)
    if not approval:
        raise HTTPException(status_code=404, detail="承認レコードが見つかりません")
    if approval.approver_id != current_user.id:
        raise HTTPException(status_code=403, detail="承認権限がありません")
    if approval.status != "pending":
        raise HTTPException(status_code=400, detail="この承認は既に処理済みです")
    return approval_crud.reject(db, approval, action.comment)


@router.get("/estimates/{estimate_id}/history")
def approval_history(
    estimate_id: int,
    db: Session = Depends(get_db),
    _: User = Depends(get_current_user),
):
    return approval_crud.get_by_estimate(db, estimate_id)
