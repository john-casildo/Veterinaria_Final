from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from sqlalchemy import func
from typing import List, Optional
from datetime import date, datetime, time
import random
from ..database import get_db
from ..models import appointment, pet, veterinarian
from ..models.invoice import Invoice
from ..models.veterinarian import Veterinarian
from ..models.medical_record import MedicalRecord
from ..schemas.appointment import Appointment, AppointmentCreate, AppointmentUpdate
from decimal import Decimal

router = APIRouter()

# --- Helper ---
def get_appointment_or_404(appointment_id: int, db: Session):
    appointment_obj = db.query(appointment.Appointment).filter(appointment.Appointment.appointment_id == appointment_id).first()
    if not appointment_obj:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Appointment not found")
    return appointment_obj

def check_pet_and_vet_exist(pet_id: Optional[int], vet_id: Optional[int], db: Session):
    """
    Verifica mascota y veterinario si se proporcionan.
    Permite valores nulos para citas de emergencia (Ejercicio 10).
    """
    if pet_id:
        pet_obj = db.query(pet.Pet).filter(pet.Pet.pet_id == pet_id).first()
        if not pet_obj:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=f"Pet with id {pet_id} not found")
    
    if vet_id:
        vet_obj = db.query(veterinarian.Veterinarian).filter(veterinarian.Veterinarian.veterinarian_id == vet_id).first()
        if not vet_obj:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=f"Veterinarian with id {vet_id} not found")
        if not vet_obj.is_active:
            raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=f"Veterinarian {vet_obj.first_name} is not active")

def _complete_appointment_and_generate_invoice(db_appointment: appointment.Appointment, db: Session):
    """
    Función interna robusta para marcar una cita como completada 
    Y generar su factura Y su historial médico (placeholder).
    Evita duplicados.
    """
    
    # --- 1. Lógica de Factura  ---
    existing_invoice = db.query(Invoice).filter(Invoice.appointment_id == db_appointment.appointment_id).first()
    
    if not existing_invoice:
        fee = Decimal("50.00") # Tarifa base
        if db_appointment.veterinarian_id:
            vet = db.query(Veterinarian.consultation_fee).filter(
                Veterinarian.veterinarian_id == db_appointment.veterinarian_id
            ).first()
            if vet and vet.consultation_fee:
                fee = vet.consultation_fee
        
        subtotal = fee
        tax_rate = Decimal("0.13")
        tax_amount = (subtotal * tax_rate).quantize(Decimal("0.01"))
        total_amount = subtotal + tax_amount
        
        last_invoice_count = db.query(func.count(Invoice.invoice_id)).scalar()
        invoice_number = f"INV-{datetime.now().year}-{last_invoice_count + 1:05d}"

        new_invoice = Invoice(
            appointment_id=db_appointment.appointment_id,
            invoice_number=invoice_number,
            issue_date=datetime.utcnow().date(),
            subtotal=subtotal,
            tax_amount=tax_amount,
            total_amount=total_amount,
            payment_status='pending'
        )
        db.add(new_invoice)
    
    # --- 2. LÓGICA DE HISTORIAL MÉDICO ---
    existing_record = db.query(MedicalRecord).filter(MedicalRecord.appointment_id == db_appointment.appointment_id).first()
    
    if not existing_record:
        # Si no existe un historial, se crea uno de marcador de posición.
        # El veterinario debería entrar luego a /medical-records/{id} (PUT) para llenarlo.
        new_record = MedicalRecord(
            appointment_id=db_appointment.appointment_id,
            diagnosis="Cita completada. Pendiente de diagnóstico.",
            treatment="Pendiente de tratamiento.",
            prescription=None,
            follow_up_required=False,
            created_at=datetime.utcnow()
        )
        db.add(new_record)

    # 3. Finalmente, se marca la cita como completada
    if db_appointment.status != 'completed':
        db_appointment.status = 'completed'
    
    try:
        db.commit()
        db.refresh(db_appointment)
    except Exception as e:
        db.rollback()
        # Nota: Se cambio el error a 500 porque es un fallo del servidor
        raise HTTPException(status_code=500, detail=f"Error al guardar factura/historial: {e}")

# --- Endpoints ---
@router.post("/", response_model=Appointment, status_code=status.HTTP_201_CREATED)
def create_appointment(appointment_data: AppointmentCreate, db: Session = Depends(get_db)):
    """Crea una nueva cita."""
    # La validación ahora permite nulos
    check_pet_and_vet_exist(appointment_data.pet_id, appointment_data.veterinarian_id, db)
    
    new_appointment = appointment.Appointment(**appointment_data.dict())
    db.add(new_appointment)
    db.commit()
    db.refresh(new_appointment)
    return new_appointment

@router.get("/", response_model=List[Appointment])
def read_appointments(skip: int = 0, limit: int = 100, db: Session = Depends(get_db)):
    """Obtiene una lista de todas las citas."""
    appointments_list = db.query(appointment.Appointment).order_by(
        appointment.Appointment.appointment_date.desc()
    ).offset(skip).limit(limit).all()
    return appointments_list

@router.get("/{appointment_id}", response_model=Appointment)
def read_appointment(appointment_id: int, db: Session = Depends(get_db)):
    """Obtiene una cita específica por ID."""
    return get_appointment_or_404(appointment_id, db)

@router.put("/{appointment_id}", response_model=Appointment)
def update_appointment(appointment_id: int, appointment_update: AppointmentUpdate, db: Session = Depends(get_db)):
    """Actualiza la información de una cita."""
    db_appointment = get_appointment_or_404(appointment_id, db)
    
    update_data = appointment_update.dict(exclude_unset=True)
    
    # Validar pet_id y vet_id si se cambian
    if 'pet_id' in update_data or 'veterinarian_id' in update_data:
        pet_id = update_data.get('pet_id', db_appointment.pet_id)
        vet_id = update_data.get('veterinarian_id', db_appointment.veterinarian_id)
        check_pet_and_vet_exist(pet_id, vet_id, db)
        
    new_status = update_data.get('status')
    old_status = db_appointment.status

    # Si el nuevo estado es 'completed' y el anterior NO lo era:
    if new_status == 'completed' and old_status != 'completed':
        # Se llama a la función centralizada
        _complete_appointment_and_generate_invoice(db_appointment, db)
        # Se actualiza el update_data por si la función cambió el estado
        update_data['status'] = 'completed'

    for key, value in update_data.items():
        # Se evita que el loop vuelva a procesar 'status' si ya lo manejamos
        if key == 'status' and new_status == 'completed' and old_status != 'completed':
            continue
        setattr(db_appointment, key, value)
        
    db.commit()
    db.refresh(db_appointment)
    return db_appointment

@router.delete("/{appointment_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_appointment(appointment_id: int, db: Session = Depends(get_db)):
    """Elimina una cita."""
    db_appointment = get_appointment_or_404(appointment_id, db)
    
    if db_appointment.status == 'completed':
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="Cannot delete a completed appointment."
        )
        
    db.delete(db_appointment)
    db.commit()
    return {"ok": True}

# --- Endpoints Específicos ---
@router.get("/today/", response_model=List[Appointment])
def read_today_appointments(db: Session = Depends(get_db)):
    """Obtiene todas las citas programadas para el día de hoy."""
    today = date.today()
    start_of_day = datetime.combine(today, time.min)
    end_of_day = datetime.combine(today, time.max)
    
    appointments_list = db.query(appointment.Appointment).filter(
        appointment.Appointment.appointment_date >= start_of_day,
        appointment.Appointment.appointment_date <= end_of_day
    ).order_by(appointment.Appointment.appointment_date).all()
    
    return appointments_list

@router.get("/pending/", response_model=List[Appointment])
def read_pending_appointments(db: Session = Depends(get_db)):
    """Obtiene todas las citas con estado 'scheduled'."""
    appointments_list = db.query(appointment.Appointment).filter(
        appointment.Appointment.status == 'scheduled'
    ).order_by(appointment.Appointment.appointment_date).all()
    
    return appointments_list

@router.put("/{appointment_id}/complete", response_model=Appointment)
def complete_appointment(appointment_id: int, db: Session = Depends(get_db)):
    """Marca una cita como 'completed' y genera la factura y el historial."""
    db_appointment = get_appointment_or_404(appointment_id, db)
    
    if db_appointment.status == 'completed':
        return db_appointment
    
    # Se llama a la función centralizada
    _complete_appointment_and_generate_invoice(db_appointment, db)
    
    return db_appointment

@router.put("/{appointment_id}/cancel", response_model=Appointment)
def cancel_appointment(appointment_id: int, db: Session = Depends(get_db)):
    """Marca una cita como 'cancelled'."""
    db_appointment = get_appointment_or_404(appointment_id, db)
    
    if db_appointment.status in ['completed', 'cancelled']:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST, 
            detail=f"No se puede cancelar una cita que ya está '{db_appointment.status}'."
        )
        
    db_appointment.status = 'cancelled'
    db.commit()
    db.refresh(db_appointment)
    return db_appointment