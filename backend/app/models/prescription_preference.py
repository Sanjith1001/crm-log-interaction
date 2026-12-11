import uuid
from datetime import datetime
from sqlalchemy import DateTime, ForeignKey, String, Text
from sqlalchemy.orm import Mapped, mapped_column, relationship
from app.models import Base


class PrescriptionPreference(Base):
    __tablename__ = "prescription_preference"

    id: Mapped[uuid.UUID] = mapped_column(primary_key=True, default=uuid.uuid4)
    hcp_id: Mapped[uuid.UUID] = mapped_column(
        ForeignKey("hcp.id", ondelete="CASCADE"), nullable=False, unique=True
    )
    preferred_product_id: Mapped[uuid.UUID | None] = mapped_column(
        ForeignKey("product.id", ondelete="SET NULL"), nullable=True
    )
    brand_preference: Mapped[str | None] = mapped_column(String(255), nullable=True)
    patient_volume: Mapped[str | None] = mapped_column(String(100), nullable=True)
    notes: Mapped[str | None] = mapped_column(Text, nullable=True)
    created_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow)
    updated_at: Mapped[datetime] = mapped_column(
        DateTime, default=datetime.utcnow, onupdate=datetime.utcnow
    )

    hcp = relationship("Hcp", back_populates="prescription_preference_record")
    preferred_product = relationship("Product")
