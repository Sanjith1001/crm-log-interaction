import uuid
from datetime import datetime
from sqlalchemy import DateTime, String
from sqlalchemy.orm import Mapped, mapped_column, relationship
from app.models import Base

class Hcp(Base):
    __tablename__ = "hcp"

    id: Mapped[uuid.UUID] = mapped_column(primary_key=True, default=uuid.uuid4)
    name: Mapped[str] = mapped_column(String(255), nullable=False)
    specialty: Mapped[str] = mapped_column(String(255), nullable=False)
    hospital: Mapped[str] = mapped_column(String(255), nullable=False)
    city: Mapped[str] = mapped_column(String(255), nullable=False)
    created_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow)
    updated_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    prescription_preference_record = relationship(
        "PrescriptionPreference",
        back_populates="hcp",
        uselist=False,
        cascade="all, delete-orphan",
    )

    @property
    def prescription_preferences(self) -> dict | None:
        pref = self.prescription_preference_record
        if not pref:
            return None
        return {
            "brand_preference": pref.brand_preference,
            "patient_volume": pref.patient_volume,
            "notes": pref.notes,
        }
