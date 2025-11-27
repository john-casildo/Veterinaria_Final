from pydantic import BaseModel
from typing import Optional
from datetime import date, datetime
from decimal import Decimal
from enum import Enum as PyEnum

# Enum de Pydantic para el estado de pago
class InvoicePaymentStatus(str, PyEnum):
    pending = 'pending'
    partial = 'partial'
    paid = 'paid'
    overdue = 'overdue'

class InvoiceBase(BaseModel):
    appointment_id: int
    invoice_number: str
    issue_date: date
    subtotal: Decimal
    tax_amount: Decimal
    total_amount: Decimal
    payment_status: InvoicePaymentStatus = 'pending'
    payment_date: Optional[datetime] = None

class InvoiceCreate(InvoiceBase):
    pass

class InvoiceUpdate(BaseModel):
    payment_status: Optional[InvoicePaymentStatus] = None
    payment_date: Optional[datetime] = None
    # Otros campos de la factura generalmente no se actualizan después de emitirse

class Invoice(InvoiceBase):
    invoice_id: int

    class Config:
        from_attributes = True