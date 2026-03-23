from datetime import datetime
from decimal import Decimal

from sqlalchemy import DateTime, ForeignKey, Index, Numeric, String, Text
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.database import Base


class EstimateItem(Base):
    __tablename__ = "estimate_items"

    id: Mapped[int] = mapped_column(primary_key=True)
    estimate_id: Mapped[int] = mapped_column(
        ForeignKey("estimates.id", ondelete="CASCADE"), nullable=False
    )
    item_no: Mapped[int] = mapped_column(nullable=False)
    item_type: Mapped[str] = mapped_column(String(20), nullable=False)
    item_master_id: Mapped[int | None] = mapped_column(
        ForeignKey("item_masters.id"), nullable=True
    )
    description: Mapped[str] = mapped_column(String(500), nullable=False)
    specification: Mapped[str | None] = mapped_column(Text)
    quantity: Mapped[Decimal] = mapped_column(Numeric(10, 2), default=Decimal("1"))
    unit: Mapped[str | None] = mapped_column(String(20))
    unit_price: Mapped[Decimal] = mapped_column(Numeric(15, 2), nullable=False)
    amount: Mapped[Decimal] = mapped_column(Numeric(15, 2), nullable=False)
    notes: Mapped[str | None] = mapped_column(Text)
    created_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow)
    updated_at: Mapped[datetime] = mapped_column(
        DateTime, default=datetime.utcnow, onupdate=datetime.utcnow
    )

    estimate = relationship("Estimate", back_populates="items")
    item_master = relationship("ItemMaster")

    __table_args__ = (
        Index("idx_estimate_items_estimate_id", "estimate_id"),
        Index("idx_estimate_items_type", "item_type"),
        Index("idx_estimate_items_no", "estimate_id", "item_no"),
    )
