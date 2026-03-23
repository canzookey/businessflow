from datetime import date, datetime
from decimal import Decimal

from sqlalchemy import Date, DateTime, ForeignKey, Index, Numeric, String, Text
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.database import Base


class Estimate(Base):
    __tablename__ = "estimates"

    id: Mapped[int] = mapped_column(primary_key=True)
    estimate_no: Mapped[str] = mapped_column(String(30), unique=True, nullable=False)
    project_id: Mapped[int] = mapped_column(ForeignKey("projects.id"), nullable=False)
    version: Mapped[int] = mapped_column(default=1)
    parent_estimate_id: Mapped[int | None] = mapped_column(
        ForeignKey("estimates.id"), nullable=True
    )

    estimate_date: Mapped[date] = mapped_column(Date, nullable=False)
    valid_until: Mapped[date | None] = mapped_column(Date)
    delivery_date: Mapped[date | None] = mapped_column(Date)

    title: Mapped[str] = mapped_column(String(200), nullable=False)
    description: Mapped[str | None] = mapped_column(Text)

    subtotal_amount: Mapped[Decimal] = mapped_column(
        Numeric(15, 2), default=Decimal("0")
    )
    tax_rate: Mapped[Decimal] = mapped_column(Numeric(5, 2), default=Decimal("10.00"))
    tax_amount: Mapped[Decimal] = mapped_column(Numeric(15, 2), default=Decimal("0"))
    total_amount: Mapped[Decimal] = mapped_column(Numeric(15, 2), default=Decimal("0"))

    status: Mapped[str] = mapped_column(String(20), default="draft")

    notes: Mapped[str | None] = mapped_column(Text)
    internal_notes: Mapped[str | None] = mapped_column(Text)

    created_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow)
    updated_at: Mapped[datetime] = mapped_column(
        DateTime, default=datetime.utcnow, onupdate=datetime.utcnow
    )
    created_by: Mapped[int] = mapped_column(ForeignKey("users.id"), nullable=False)
    deleted_at: Mapped[datetime | None] = mapped_column(DateTime, nullable=True)

    project = relationship("Project", back_populates="estimates")
    creator = relationship("User", back_populates="estimates", foreign_keys=[created_by])
    items = relationship(
        "EstimateItem", back_populates="estimate", cascade="all, delete-orphan"
    )
    approvals = relationship(
        "ApprovalWorkflow", back_populates="estimate", cascade="all, delete-orphan"
    )
    parent_estimate = relationship("Estimate", remote_side="Estimate.id")

    __table_args__ = (
        Index("idx_estimates_project_id", "project_id"),
        Index("idx_estimates_status", "status"),
        Index("idx_estimates_date", "estimate_date"),
        Index("idx_estimates_created_by", "created_by"),
        Index("idx_estimates_project_status", "project_id", "status"),
    )
