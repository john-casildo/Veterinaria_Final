from pydantic import BaseModel
from typing import Optional

class VaccineBase(BaseModel):
    name: str
    manufacturer: Optional[str] = None
    species_applicable: Optional[str] = None

class VaccineCreate(VaccineBase):
    pass

class Vaccine(VaccineBase):
    vaccine_id: int

    class Config:
        from_attributes = True