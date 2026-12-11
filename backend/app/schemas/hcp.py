import uuid
from datetime import datetime
from pydantic import BaseModel


class PrescriptionPreferenceRead(BaseModel):
    brand_preference: str | None = None
    patient_volume: str | None = None
    notes: str | None = None

    class Config:
        from_attributes = True


class HcpBase(BaseModel):
    name: str
    specialty: str
    hospital: str
    city: str
    prescription_preferences: dict | None = None


class HcpCreate(HcpBase):
    id: uuid.UUID | None = None


class HcpRead(HcpBase):
    id: uuid.UUID
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True
