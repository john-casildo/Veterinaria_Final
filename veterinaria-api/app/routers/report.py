from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from sqlalchemy import func
from typing import List, Optional
from datetime import date, datetime, timedelta, time
from decimal import Decimal
from ..database import get_db
from ..models import invoice, veterinarian, pet, vaccination_record, vaccine 
from ..schemas.veterinarian import Veterinarian
from ..schemas.report import VaccinationAlert

router = APIRouter()

@router.get("/revenue", tags=["Reports"])
def get_revenue_report(start_date: date, end_date: date, db: Session = Depends(get_db)):
    """Calcula los ingresos totales (facturas pagadas) en un rango de fechas."""
    
    # --- CAMBIO DE LÓGICA ---
    # Se convierte las 'date' (fecha) a 'datetime' (fecha y hora)
    # para asegurar se de incluir el día completo.
    
    # start_date (ej: 2025-11-15) se convierte en 2025-11-15 00:00:00
    start_of_day = datetime.combine(start_date, time.min)
    
    # end_date (ej: 2025-11-15) se convierte en 2025-11-15 23:59:59
    end_of_day = datetime.combine(end_date, time.max)

    total_revenue = db.query(func.sum(invoice.Invoice.total_amount)).filter(
        invoice.Invoice.payment_status == 'paid',
        
        # --- CAMBIO EN LA CONSULTA ---
        # Se usan los nuevos valores de datetime para la consulta
        invoice.Invoice.payment_date >= start_of_day,
        invoice.Invoice.payment_date <= end_of_day
    ).scalar()
    
    return {
        "start_date": start_date,
        "end_date": end_date,
        "total_revenue": total_revenue or Decimal("0.00")
    }
@router.get("/popular-veterinarians", response_model=List[Veterinarian], tags=["Reports"])
def get_popular_veterinarians(limit: int = 5, db: Session = Depends(get_db)):
    """
    Obtiene los veterinarios más populares basados en su
    'total_appointments' (calculado en Migración 5).
    """
    popular_vets = db.query(veterinarian.Veterinarian).filter(
        veterinarian.Veterinarian.is_active == True
    ).order_by(
        veterinarian.Veterinarian.total_appointments.desc(),
        veterinarian.Veterinarian.rating.desc()
    ).limit(limit).all()
    
    return popular_vets

@router.get("/vaccination-alerts", response_model=List[VaccinationAlert], tags=["Reports"])
def get_vaccination_alerts(days_ahead: int = 30, db: Session = Depends(get_db)):
    """
    Busca mascotas con vacunas próximas a vencer (next_dose_date)
    en los próximos 'days_ahead' días.
    """
    today = date.today()
    end_date = today + timedelta(days=days_ahead)
    
    alerts = db.query(
        pet.Pet.name.label('pet_name'),
        vaccine.Vaccine.name.label('vaccine_name'), 
        vaccination_record.VaccinationRecord.next_dose_date
    ).join(
        vaccination_record.VaccinationRecord, pet.Pet.pet_id == vaccination_record.VaccinationRecord.pet_id
    ).join(
        vaccine.Vaccine, vaccine.Vaccine.vaccine_id == vaccination_record.VaccinationRecord.vaccine_id 
    ).filter(
        vaccination_record.VaccinationRecord.next_dose_date >= today,
        vaccination_record.VaccinationRecord.next_dose_date <= end_date
    ).order_by(vaccination_record.VaccinationRecord.next_dose_date).all()
    
    return alerts