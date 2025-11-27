from pydantic import BaseModel
from typing import Optional
from datetime import datetime

from enum import Enum as PyEnum

class AppointmentStatus(str, PyEnum):
    scheduled = 'scheduled'
    completed = 'completed'
    cancelled = 'cancelled'
    no_show = 'no_show'

class AppointmentBase(BaseModel):
    #cambio para el ejercicio 10
    pet_id: Optional[int] = None
    veterinarian_id: Optional[int] = None
    
    appointment_date: datetime
    reason: Optional[str] = None
    status: AppointmentStatus = 'scheduled'
    notes: Optional[str] = None

class AppointmentCreate(AppointmentBase):
    pass

class AppointmentUpdate(BaseModel):
    pet_id: Optional[int] = None
    veterinarian_id: Optional[int] = None
    appointment_date: Optional[datetime] = None
    reason: Optional[str] = None
    status: Optional[AppointmentStatus] = None
    notes: Optional[str] = None

class Appointment(AppointmentBase):
    appointment_id: int
    created_at: datetime

    class Config:
        from_attributes = True