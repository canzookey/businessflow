from datetime import datetime

from sqlalchemy import select
from sqlalchemy.orm import Session, joinedload

from app.models.approval import ApprovalWorkflow
from app.models.estimate import Estimate


def get_by_id(db: Session, approval_id: int) -> ApprovalWorkflow | None:
    return db.scalars(
        select(ApprovalWorkflow)
        .options(joinedload(ApprovalWorkflow.estimate), joinedload(ApprovalWorkflow.approver))
        .where(ApprovalWorkflow.id == approval_id)
    ).first()


def get_pending_by_approver(db: Session, approver_id: int) -> list[ApprovalWorkflow]:
    return list(
        db.scalars(
            select(ApprovalWorkflow)
            .options(joinedload(ApprovalWorkflow.estimate), joinedload(ApprovalWorkflow.approver))
            .where(
                ApprovalWorkflow.approver_id == approver_id,
                ApprovalWorkflow.status == "pending",
            )
            .order_by(ApprovalWorkflow.requested_at.desc())
        ).unique().all()
    )


def get_by_estimate(db: Session, estimate_id: int) -> list[ApprovalWorkflow]:
    return list(
        db.scalars(
            select(ApprovalWorkflow)
            .options(joinedload(ApprovalWorkflow.approver))
            .where(ApprovalWorkflow.estimate_id == estimate_id)
            .order_by(ApprovalWorkflow.requested_at.desc())
        ).unique().all()
    )


def submit_for_approval(db: Session, estimate: Estimate, approver_id: int) -> ApprovalWorkflow:
    estimate.status = "pending_approval"
    approval = ApprovalWorkflow(
        estimate_id=estimate.id,
        approver_id=approver_id,
        status="pending",
    )
    db.add(approval)
    db.commit()
    db.refresh(approval)
    return approval


def approve(db: Session, approval: ApprovalWorkflow, comment: str | None = None) -> ApprovalWorkflow:
    approval.status = "approved"
    approval.comment = comment
    approval.responded_at = datetime.utcnow()
    approval.estimate.status = "approved"
    db.commit()
    db.refresh(approval)
    return approval


def reject(db: Session, approval: ApprovalWorkflow, comment: str | None = None) -> ApprovalWorkflow:
    approval.status = "rejected"
    approval.comment = comment
    approval.responded_at = datetime.utcnow()
    approval.estimate.status = "rejected"
    db.commit()
    db.refresh(approval)
    return approval
