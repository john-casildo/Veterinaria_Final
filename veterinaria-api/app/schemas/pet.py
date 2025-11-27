from pydantic import BaseModel
from typing import Optional
from datetime import date, datetime

# Usamos el Enum de Python para validar
from enum import Enum as PyEnum

class PetSpecies(str, PyEnum):
    dog = 'dog'
    cat = 'cat'
    bird = 'bird'
    rabbit = 'rabbit'
    other = 'other'

class PetBase(BaseModel):
    name: str
    species: PetSpecies
    breed: Optional[str] = None
    birth_date: Optional[date] = None
    weight: Optional[float] = None # Pydantic maneja Decimal como float
    owner_id: int
    microchip_number: Optional[str] = None
    is_neutered: bool = False
    blood_type: Optional[str] = None
    last_visit_date: Optional[date] = None
    visit_count: int = 0

class PetCreate(PetBase):
    pass

class PetUpdate(BaseModel):
    name: Optional[str] = None
    species: Optional[PetSpecies] = None
    breed: Optional[str] = None
    birth_date: Optional[date] = None
    weight: Optional[float] = None
    owner_id: Optional[int] = None # Permitir cambiar de dueño
    
    microchip_number: Optional[str] = None
    is_neutered: Optional[bool] = None
    blood_type: Optional[str] = None
    
    # last_visit_date y visit_count no deberían ser editables
    # directamente, se calculan.

class Pet(PetBase):
    pet_id: int
    registration_date: datetime

    class Config:
        from_attributes = True