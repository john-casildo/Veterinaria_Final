from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from typing import List
from ..database import get_db
from ..models import pet, owner, appointment, medical_record, vaccination_record
from ..schemas.pet import Pet, PetCreate, PetUpdate
from ..schemas.medical_record import MedicalRecord
from ..schemas.vaccination_record import VaccinationRecord

router = APIRouter()

# --- Helper ---
def get_pet_or_404(pet_id: int, db: Session):
    pet_obj = db.query(pet.Pet).filter(pet.Pet.pet_id == pet_id).first()
    if not pet_obj:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Pet not found")
    return pet_obj

def check_owner_exists(owner_id: int, db: Session):
    """Verifica si el owner_id existe antes de crear/actualizar la mascota."""
    owner_obj = db.query(owner.Owner).filter(owner.Owner.owner_id == owner_id).first()
    if not owner_obj:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=f"Owner with id {owner_id} not found")

# --- Endpoints ---
@router.post("/", response_model=Pet, status_code=status.HTTP_201_CREATED)
def create_pet(pet_data: PetCreate, db: Session = Depends(get_db)):
    """Registra una nueva mascota."""
    check_owner_exists(pet_data.owner_id, db)
        
    new_pet = pet.Pet(**pet_data.dict())
    db.add(new_pet)
    db.commit()
    db.refresh(new_pet)
    return new_pet

@router.get("/", response_model=List[Pet])
def read_pets(skip: int = 0, limit: int = 100, db: Session = Depends(get_db)):
    """Obtiene una lista de todas las mascotas."""
    pets_list = db.query(pet.Pet).offset(skip).limit(limit).all()
    return pets_list

@router.get("/{pet_id}", response_model=Pet)
def read_pet(pet_id: int, db: Session = Depends(get_db)):
    """Obtiene una mascota específica por ID."""
    return get_pet_or_404(pet_id, db)

@router.put("/{pet_id}", response_model=Pet)
def update_pet(pet_id: int, pet_update: PetUpdate, db: Session = Depends(get_db)):
    """Actualiza la información de una mascota."""
    db_pet = get_pet_or_404(pet_id, db)
    
    update_data = pet_update.dict(exclude_unset=True)
    
    if 'owner_id' in update_data:
        check_owner_exists(update_data['owner_id'], db)
        
    for key, value in update_data.items():
        setattr(db_pet, key, value)
        
    db.commit()
    db.refresh(db_pet)
    return db_pet

@router.delete("/{pet_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_pet(pet_id: int, db: Session = Depends(get_db)):
    """Elimina una mascota."""
    db_pet = get_pet_or_404(pet_id, db)

    if db_pet.appointments:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            # Mensaje en español para el frontend
            detail="No se puede eliminar la mascota: Tiene citas asociadas. Cancele o elimine las citas primero."
        )
    
    if db_pet.vaccination_records:
        raise HTTPException(status_code=409, detail="No se puede eliminar: Tiene vacunas asociadas.")

    db.delete(db_pet)
    db.commit()
    return None

# --- Endpoints Específicos (Post-Migraciones) ---

@router.get("/{pet_id}/medical-history", response_model=List[MedicalRecord])
def read_pet_medical_history(pet_id: int, db: Session = Depends(get_db)):
    """Obtiene el historial médico completo (Post-Migración 1)."""
    get_pet_or_404(pet_id, db)
    
    history = db.query(medical_record.MedicalRecord).join(
        appointment.Appointment, 
        medical_record.MedicalRecord.appointment_id == appointment.Appointment.appointment_id
    ).filter(
        appointment.Appointment.pet_id == pet_id
    ).order_by(
        appointment.Appointment.appointment_date.desc()
    ).all()
    
    return history

@router.get("/{pet_id}/vaccinations", response_model=List[VaccinationRecord])
def read_pet_vaccinations(pet_id: int, db: Session = Depends(get_db)):
    """Obtiene el registro de vacunas (Post-Migración 2)."""
    db_pet = get_pet_or_404(pet_id, db)
    # La relación 'back_populates' definida en el modelo Pet
    return db_pet.vaccination_records