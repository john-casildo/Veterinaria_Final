from sqlalchemy import Column, Integer, String, Date, DateTime, Enum, Numeric, ForeignKey
from sqlalchemy.orm import relationship
from ..database import Base

# Define el Enum para 'payment_status'
payment_status_enum = Enum('pending', 'partial', 'paid', 'overdue', name='payment_status_enum', create_type=False)

class Invoice(Base):
    __tablename__ = "invoices"

    invoice_id = Column(Integer, primary_key=True, index=True)
    
    # Clave foránea (FK) que apunta a la cita
    # Una cita solo puede tener UNA factura
    appointment_id = Column(Integer, ForeignKey("appointments.appointment_id"), unique=True, nullable=False)
    
    invoice_number = Column(String(50), unique=True, nullable=False, index=True)
    issue_date = Column(Date, nullable=False)
    subtotal = Column(Numeric(10, 2), nullable=False)
    tax_amount = Column(Numeric(10, 2), nullable=False)
    total_amount = Column(Numeric(10, 2), nullable=False)
    payment_status = Column(payment_status_enum, nullable=False, default='pending')
    payment_date = Column(DateTime, nullable=True) # Nulo hasta que se pague

    # Relación: Una factura pertenece a UNA cita
    appointment = relationship("Appointment", back_populates="invoice")