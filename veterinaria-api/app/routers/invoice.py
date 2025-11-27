from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from typing import List
import datetime

from ..database import get_db
from ..models import invoice, appointment
from ..schemas.invoice import Invoice, InvoiceCreate, InvoiceUpdate, InvoicePaymentStatus

router = APIRouter()

def get_invoice_or_404(invoice_id: int, db: Session):
    invoice_obj = db.query(invoice.Invoice).filter(invoice.Invoice.invoice_id == invoice_id).first()
    if not invoice_obj:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Invoice not found")
    return invoice_obj

@router.get("/", response_model=List[Invoice])
def read_invoices(skip: int = 0, limit: int = 100, db: Session = Depends(get_db)):
    """Obtiene una lista de todas las facturas."""
    invoices = db.query(invoice.Invoice).offset(skip).limit(limit).all()
    return invoices

@router.get("/pending", response_model=List[Invoice])
def read_pending_invoices(db: Session = Depends(get_db)):
    """Obtiene todas las facturas pendientes de pago ('pending' o 'overdue')."""
    pending_statuses = [InvoicePaymentStatus.pending, InvoicePaymentStatus.overdue, InvoicePaymentStatus.partial]
    invoices = db.query(invoice.Invoice).filter(
        invoice.Invoice.payment_status.in_(pending_statuses)
    ).order_by(invoice.Invoice.issue_date).all()
    return invoices

@router.get("/{invoice_id}", response_model=Invoice)
def read_invoice(invoice_id: int, db: Session = Depends(get_db)):
    """Obtiene una factura específica por ID."""
    return get_invoice_or_404(invoice_id, db)

@router.post("/{invoice_id}/pay", response_model=Invoice)
def pay_invoice(invoice_id: int, db: Session = Depends(get_db)):
    """Registra el pago de una factura (la marca como 'paid')."""
    db_invoice = get_invoice_or_404(invoice_id, db)
    
    if db_invoice.payment_status == InvoicePaymentStatus.paid:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Invoice is already paid")
        
    db_invoice.payment_status = InvoicePaymentStatus.paid
    db_invoice.payment_date = datetime.datetime.utcnow()
    
    db.commit()
    db.refresh(db_invoice)
    return db_invoice

# Nota: POST y PUT para Invoices no se piden, ya que se crean
# automáticamente por la migración o deberían crearse por un
# proceso interno al completar una cita (lógica de negocio más compleja).