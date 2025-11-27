from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from typing import List

from ..database import get_db
from ..models import medical_record, appointment
from ..schemas.medical_record import MedicalRecord, MedicalRecordCreate, MedicalRecordUpdate

router = APIRouter()

def get_record_or_404(record_id: int, db: Session):
    record = db.query(medical_record.MedicalRecord).filter(medical_record.MedicalRecord.record_id == record_id).first()
    if not record:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Medical record not found")
    return record

@router.post("/", response_model=MedicalRecord, status_code=status.HTTP_201_CREATED)
def create_medical_record(record_data: MedicalRecordCreate, db: Session = Depends(get_db)):
    """Crea un nuevo historial médico."""
    
    # Validar que la cita exista
    app = db.query(appointment.Appointment).filter(appointment.Appointment.appointment_id == record_data.appointment_id).first()
    if not app:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Appointment not found")

    # Validar que la cita no tenga ya un historial (1:1)
    existing_record = db.query(medical_record.MedicalRecord).filter(medical_record.MedicalRecord.appointment_id == record_data.appointment_id).first()
    if existing_record:
        raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail="Appointment already has a medical record")

    new_record = medical_record.MedicalRecord(**record_data.dict())
    db.add(new_record)
    
    # Opcional: Marcar la cita como 'completed' al crear el historial
    if app.status != 'completed':
        app.status = 'completed'
        
    db.commit()
    db.refresh(new_record)
    return new_record

@router.get("/", response_model=List[MedicalRecord])
def read_medical_records(skip: int = 0, limit: int = 100, db: Session = Depends(get_db)):
    """Obtiene una lista de todos los historiales médicos."""
    records = db.query(medical_record.MedicalRecord).offset(skip).limit(limit).all()
    return records

@router.get("/{record_id}", response_model=MedicalRecord)
def read_medical_record(record_id: int, db: Session = Depends(get_db)):
    """Obtiene un historial médico específico por ID."""
    return get_record_or_404(record_id, db)

@router.put("/{record_id}", response_model=MedicalRecord)
def update_medical_record(record_id: int, record_update: MedicalRecordUpdate, db: Session = Depends(get_db)):
    """Actualiza un historial médico."""
    db_record = get_record_or_404(record_id, db)
    
    update_data = record_update.dict(exclude_unset=True)
    for key, value in update_data.items():
        setattr(db_record, key, value)
        
    db.commit()
    db.refresh(db_record)
    return db_record