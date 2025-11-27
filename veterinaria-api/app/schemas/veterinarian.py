from pydantic import BaseModel, EmailStr
from typing import Optional
from datetime import date
from decimal import Decimal

# Schema base (campos comunes para creación y actualización)
class VeterinarianBase(BaseModel):
    license_number: str
    first_name: str
    last_name: str
    email: EmailStr
    phone: Optional[str] = None
    specialization: Optional[str] = None
    hire_date: Optional[date] = None
    is_active: bool = True
    # Movidos desde VeterinarianUpdate para que aparezcan en las respuestas GET
    consultation_fee: Optional[Decimal] = None
    rating: Optional[Decimal] = None
    total_appointments: int = 0

# Schema para la creación (hereda de Base)
class VeterinarianCreate(VeterinarianBase):
    pass

# Schema para la actualización (todos los campos opcionales)
class VeterinarianUpdate(BaseModel):
    license_number: Optional[str] = None
    first_name: Optional[str] = None
    last_name: Optional[str] = None
    email: Optional[EmailStr] = None
    phone: Optional[str] = None
    specialization: Optional[str] = None
    hire_date: Optional[date] = None
    is_active: Optional[bool] = None
    # Los campos se movieron a VeterinarianBase
    consultation_fee: Optional[Decimal] = None
    rating: Optional[Decimal] = None
    total_appointments: int = 0 

# Schema para leer datos (el que se retorna desde la API)
class Veterinarian(VeterinarianBase):
    veterinarian_id: int

    class Config:
        from_attributes = True