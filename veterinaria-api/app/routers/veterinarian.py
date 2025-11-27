from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from typing import List
from datetime import date, datetime, time

# --- IMPORTACIONES CORREGIDAS ---
from ..database import get_db
from ..models import veterinarian, appointment # Importamos los módulos que usamos
from ..schemas.veterinarian import Veterinarian, VeterinarianCreate, VeterinarianUpdate
from ..schemas.appointment import Appointment
# -----------------------------

router = APIRouter()

# --- Funciones de Utilidad (Helpers) ---
def get_veterinarian_or_404(vet_id: int, db: Session):
    """Obtiene un veterinario por ID o devuelve un error 404."""
    # Usamos el modelo importado
    vet = db.query(veterinarian.Veterinarian).filter(veterinarian.Veterinarian.veterinarian_id == vet_id).first()
    if not vet:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Veterinarian not found")
    return vet

# --- Endpoints ---
@router.post("/", response_model=Veterinarian, status_code=status.HTTP_201_CREATED)
def create_veterinarian(vet: VeterinarianCreate, db: Session = Depends(get_db)):
    """Crea un nuevo veterinario."""
    db_vet = db.query(veterinarian.Veterinarian).filter(
        (veterinarian.Veterinarian.email == vet.email) | 
        (veterinarian.Veterinarian.license_number == vet.license_number)
    ).first()
    if db_vet:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Email or license number already registered")
    
    new_vet = veterinarian.Veterinarian(**vet.dict())
    db.add(new_vet)
    db.commit()
    db.refresh(new_vet)
    return new_vet

@router.get("/", response_model=List[Veterinarian])
def read_veterinarians(skip: int = 0, limit: int = 100, db: Session = Depends(get_db)):
    """Obtiene una lista de todos los veterinarios."""
    veterinarians_list = db.query(veterinarian.Veterinarian).offset(skip).limit(limit).all() # ARREGLADO
    return veterinarians_list

@router.get("/{vet_id}", response_model=Veterinarian)
def read_veterinarian(vet_id: int, db: Session = Depends(get_db)):
    """Obtiene un veterinario específico por ID."""
    vet = get_veterinarian_or_404(vet_id, db)
    return vet

@router.put("/{vet_id}", response_model=Veterinarian)
def update_veterinarian(vet_id: int, vet_update: VeterinarianUpdate, db: Session = Depends(get_db)):
    """Actualiza la información de un veterinario."""
    db_vet = get_veterinarian_or_404(vet_id, db)
    update_data = vet_update.dict(exclude_unset=True)
    for key, value in update_data.items():
        setattr(db_vet, key, value)
    db.commit()
    db.refresh(db_vet)
    return db_vet

@router.delete("/{vet_id}", response_model=Veterinarian)
def delete_veterinarian(vet_id: int, db: Session = Depends(get_db)):
    """Elimina un veterinario (o lo marca como inactivo)."""
    db_vet = get_veterinarian_or_404(vet_id, db)
    db_vet.is_active = False
    db.commit()
    db.refresh(db_vet)
    return db_vet

# --- Endpoints Específicos ---
@router.get("/{vet_id}/appointments", response_model=List[Appointment])
def read_veterinarian_appointments(vet_id: int, db: Session = Depends(get_db)):
    """Obtiene todas las citas asignadas a un veterinario."""
    get_veterinarian_or_404(vet_id, db)
    appointments_list = db.query(appointment.Appointment).filter(
        appointment.Appointment.veterinarian_id == vet_id
    ).all()
    return appointments_list

@router.get("/{vet_id}/schedule", response_model=List[Appointment])
def read_veterinarian_schedule(vet_id: int, date: date, db: Session = Depends(get_db)):
    """Obtiene la agenda (citas) de un veterinario para una fecha específica."""
    get_veterinarian_or_404(vet_id, db)
    start_of_day = datetime.combine(date, time.min)
    end_of_day = datetime.combine(date, time.max)
    appointments_list = db.query(appointment.Appointment).filter(
        appointment.Appointment.veterinarian_id == vet_id,
        appointment.Appointment.appointment_date >= start_of_day,
        appointment.Appointment.appointment_date <= end_of_day,
        appointment.Appointment.status == 'scheduled'
    ).order_by(appointment.Appointment.appointment_date).all()
    return appointments_list