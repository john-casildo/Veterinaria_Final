from pydantic import BaseModel
from typing import Optional
from datetime import datetime

class MedicalRecordBase(BaseModel):
    appointment_id: int
    diagnosis: str
    treatment: str
    prescription: Optional[str] = None
    follow_up_required: bool = False

class MedicalRecordCreate(MedicalRecordBase):
    pass

class MedicalRecordUpdate(BaseModel):
    diagnosis: Optional[str] = None
    treatment: Optional[str] = None
    prescription: Optional[str] = None
    follow_up_required: Optional[bool] = None

class MedicalRecord(MedicalRecordBase):
    record_id: int
    created_at: datetime

    class Config:
        from_attributes = True # Usamos from_attributes (el nuevo orm_mode)