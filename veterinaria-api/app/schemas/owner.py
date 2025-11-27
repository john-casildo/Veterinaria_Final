from pydantic import BaseModel, EmailStr
from typing import Optional
from datetime import datetime
from enum import Enum as PyEnum
from .pet import PetCreate

class PaymentMethod(str, PyEnum):
    cash = 'cash'
    credit = 'credit'
    debit = 'debit'
    insurance = 'insurance'

class OwnerBase(BaseModel):
    first_name: str
    last_name: str
    email: EmailStr
    phone: Optional[str] = None
    address: Optional[str] = None
    emergency_contact: Optional[str] = None
    preferred_payment_method: Optional[PaymentMethod] = None

class OwnerCreate(OwnerBase):
    pass

# --- NUEVO SCHEMA ---
class OwnerWithPetCreate(BaseModel):
    owner: OwnerCreate
    pet: PetCreate

class OwnerUpdate(BaseModel):
    first_name: Optional[str] = None
    last_name: Optional[str] = None
    email: Optional[EmailStr] = None
    phone: Optional[str] = None
    address: Optional[str] = None
    emergency_contact: Optional[str] = None
    preferred_payment_method: Optional[PaymentMethod] = None

class Owner(OwnerBase):
    owner_id: int
    registration_date: datetime

    class Config:
        from_attributes = True