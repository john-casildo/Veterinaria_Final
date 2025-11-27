from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from typing import List
from datetime import date

from ..database import get_db
from ..models import vaccine, vaccination_record, pet, veterinarian
from ..schemas.vaccine import Vaccine, VaccineCreate
from ..schemas.vaccination_record import VaccinationRecord, VaccinationRecordCreate

router = APIRouter()

# --- Helpers ---
def get_pet_or_404(pet_id: int, db: Session):
    pet_obj = db.query(pet.Pet).filter(pet.Pet.pet_id == pet_id).first()
    if not pet_obj:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Pet not found")
    return pet_obj

def get_vaccine_or_404(vaccine_id: int, db: Session):
    vaccine_obj = db.query(vaccine.Vaccine).filter(vaccine.Vaccine.vaccine_id == vaccine_id).first()
    if not vaccine_obj:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Vaccine not found")
    return vaccine_obj

def get_vet_or_404(vet_id: int, db: Session):
    vet_obj = db.query(veterinarian.Veterinarian).filter(veterinarian.Veterinarian.veterinarian_id == vet_id).first()
    if not vet_obj:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Veterinarian not found")
    return vet_obj

# --- Endpoints VACCINES (Catálogo) ---

@router.post("/vaccines", response_model=Vaccine, status_code=status.HTTP_201_CREATED, tags=["Vaccines"])
def create_vaccine(vaccine_data: VaccineCreate, db: Session = Depends(get_db)):
    """Crea un nuevo tipo de vacuna en el catálogo."""
    new_vaccine = vaccine.Vaccine(**vaccine_data.dict())
    db.add(new_vaccine)
    db.commit()
    db.refresh(new_vaccine)
    return new_vaccine

@router.get("/vaccines", response_model=List[Vaccine], tags=["Vaccines"])
def read_vaccines(skip: int = 0, limit: int = 100, db: Session = Depends(get_db)):
    """Obtiene la lista de todas las vacunas del catálogo."""
    vaccines = db.query(vaccine.Vaccine).offset(skip).limit(limit).all()
    return vaccines

# --- Endpoints VACCINATION RECORDS (Registros) ---

@router.post("/vaccination-records", response_model=VaccinationRecord, status_code=status.HTTP_201_CREATED, tags=["Vaccination Records"])
def create_vaccination_record(record_data: VaccinationRecordCreate, db: Session = Depends(get_db)):
    """Registra la aplicación de una vacuna a una mascota."""
    
    # Validar IDs
    get_pet_or_404(record_data.pet_id, db)
    get_vaccine_or_404(record_data.vaccine_id, db)
    get_vet_or_404(record_data.veterinarian_id, db)
    
    new_record = vaccination_record.VaccinationRecord(**record_data.dict())
    db.add(new_record)
    db.commit()
    db.refresh(new_record)
    return new_record

@router.get("/vaccination-records", response_model=List[VaccinationRecord], tags=["Vaccination Records"])
def read_vaccination_records(skip: int = 0, limit: int = 100, db: Session = Depends(get_db)):
    """Obtiene todos los registros de vacunación aplicados."""
    records = db.query(vaccination_record.VaccinationRecord).offset(skip).limit(limit).all()
    return records

# --- Endpoints Específicos (Requeridos) ---

@router.get("/pets/{pet_id}/vaccination-schedule", response_model=List[VaccinationRecord], tags=["Pets"])
def read_pet_vaccination_schedule(pet_id: int, db: Session = Depends(get_db)):
    """
    Obtiene las vacunas de una mascota que tienen una 'next_dose_date'
    programada en el futuro.
    """
    get_pet_or_404(pet_id, db)
    today = date.today()
    
    schedule = db.query(vaccination_record.VaccinationRecord).filter(
        vaccination_record.VaccinationRecord.pet_id == pet_id,
        vaccination_record.VaccinationRecord.next_dose_date != None,
        vaccination_record.VaccinationRecord.next_dose_date >= today
    ).order_by(vaccination_record.VaccinationRecord.next_dose_date).all()
    
    return schedule