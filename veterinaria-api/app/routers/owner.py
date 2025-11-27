from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from typing import List
from ..database import get_db
from ..models import owner, pet, appointment
from ..schemas.owner import Owner, OwnerCreate, OwnerUpdate, OwnerWithPetCreate
from ..schemas.pet import Pet
from ..schemas.appointment import Appointment

router = APIRouter()

# --- Helper ---
def get_owner_or_404(owner_id: int, db: Session):
    owner_obj = db.query(owner.Owner).filter(owner.Owner.owner_id == owner_id).first()
    if not owner_obj:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Owner not found")
    return owner_obj

# --- Endpoints ---
# Modificado para cumplir con el requisito del ejercicio 10 y cambios hechos en la API
@router.post("/", response_model=Owner, status_code=status.HTTP_201_CREATED)
def create_owner(data: OwnerWithPetCreate, db: Session = Depends(get_db)):
    """
    Crea un nuevo dueño Y su primera mascota (Requisito Ejercicio 10).
    Esto asegura que ningún dueño exista sin al menos una mascota.
    """
    
    # 1. Validar email del dueño
    db_owner = db.query(owner.Owner).filter(owner.Owner.email == data.owner.email).first()
    if db_owner:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Owner email already registered")

    # 2. Crear el dueño
    new_owner = owner.Owner(**data.owner.dict())
    
    # 3. Crear la mascota
    # Se usa un try/except para la transacción
    try:
        db.add(new_owner)
        db.commit() # Se guarda el dueño primero para obtener su ID
        db.refresh(new_owner)
        
        # 4. Asigna el ID del nuevo dueño a la mascota y crearla
        pet_data = data.pet.dict()
        pet_data['owner_id'] = new_owner.owner_id # Se vincula la mascota al dueño
        
        new_pet = pet.Pet(**pet_data)
        db.add(new_pet)
        db.commit()
        db.refresh(new_owner) # Se refresca al dueño para que la relación 'pets' se actualice
        
        return new_owner
        
    except Exception as e:
        db.rollback() # Si falla la creación de la mascota, se deshace la creación del dueño
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to create owner and pet transaction: {e}"
        )

@router.get("/", response_model=List[Owner])
def read_owners(skip: int = 0, limit: int = 100, db: Session = Depends(get_db)):
    """Obtiene una lista de todos los dueños."""
    owners_list = db.query(owner.Owner).offset(skip).limit(limit).all()
    return owners_list

@router.get("/{owner_id}", response_model=Owner)
def read_owner(owner_id: int, db: Session = Depends(get_db)):
    """Obtiene un dueño específico por ID."""
    return get_owner_or_404(owner_id, db)

@router.put("/{owner_id}", response_model=Owner)
def update_owner(owner_id: int, owner_update: OwnerUpdate, db: Session = Depends(get_db)):
    """Actualiza la información de un dueño."""
    db_owner = get_owner_or_404(owner_id, db)
    
    update_data = owner_update.dict(exclude_unset=True)
    for key, value in update_data.items():
        setattr(db_owner, key, value)
        
    db.commit()
    db.refresh(db_owner)
    return db_owner

@router.delete("/{owner_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_owner(owner_id: int, db: Session = Depends(get_db)):
    """Elimina un dueño."""
    db_owner = get_owner_or_404(owner_id, db)
    
    if db_owner.pets:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            # Mensaje en español para el frontend
            detail="No se puede eliminar el dueño: Hay mascotas asociadas. Elimine las mascotas primero."
        )
        
    db.delete(db_owner)
    db.commit()
    
    return None

# --- Endpoints Específicos ---
@router.get("/{owner_id}/pets", response_model=List[Pet])
def read_owner_pets(owner_id: int, db: Session = Depends(get_db)):
    """Obtiene todas las mascotas de un dueño específico."""
    owner_obj = get_owner_or_404(owner_id, db)
    return owner_obj.pets

@router.get("/{owner_id}/appointments", response_model=List[Appointment])
def read_owner_appointments(owner_id: int, db: Session = Depends(get_db)):
    """Obtiene el historial de citas de todas las mascotas de un dueño."""
    get_owner_or_404(owner_id, db)
    
    pet_ids = [p.pet_id for p in db.query(pet.Pet.pet_id).filter(pet.Pet.owner_id == owner_id).all()]
    
    if not pet_ids:
        return []

    appointments_list = db.query(appointment.Appointment).filter(
        appointment.Appointment.pet_id.in_(pet_ids)
    ).order_by(appointment.Appointment.appointment_date.desc()).all()
    
    return appointments_list