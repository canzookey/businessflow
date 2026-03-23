from datetime import datetime

from pydantic import BaseModel


class ApprovalRequest(BaseModel):
    approver_id: int


class ApprovalAction(BaseModel):
    comment: str | None = None


class ApprovalOut(BaseModel):
    id: int
    estimate_id: int
    approver_id: int
    approver_name: str | None = None
    status: str
    comment: str | None = None
    requested_at: datetime
    responded_at: datetime | None = None

    class Config:
        from_attributes = True
