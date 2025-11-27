from pydantic import BaseModel
from typing import Optional
from datetime import date

class VaccinationRecordBase(BaseModel):
    pet_id: int
    vaccine_id: int
    vaccination_date: date
    next_dose_date: Optional[date] = None
    veterinarian_id: int
    batch_number: Optional[str] = None

class VaccinationRecordCreate(VaccinationRecordBase):
    pass

class VaccinationRecord(VaccinationRecordBase):
    vaccination_id: int

    class Config:
        from_attributes = True