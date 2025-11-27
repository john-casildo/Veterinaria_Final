from sqlalchemy import Column, Integer, Text, DateTime, Enum, ForeignKey
from sqlalchemy.orm import relationship
from ..database import Base
import datetime

# Definimos el Enum para 'status'
status_enum = Enum('scheduled', 'completed', 'cancelled', 'no_show', name='appointment_status_enum')

class Appointment(Base):
    __tablename__ = "appointments"

    appointment_id = Column(Integer, primary_key=True, index=True)
    
    # Hechos nullable=True para permitir citas de emergencia (Ejercicio 10)
    
    # Clave foránea para la mascota
    pet_id = Column(Integer, ForeignKey("pets.pet_id"), nullable=True)
    
    # Clave foránea para el veterinario
    veterinarian_id = Column(Integer, ForeignKey("veterinarians.veterinarian_id"), nullable=True)
    
    appointment_date = Column(DateTime, nullable=False)
    reason = Column(Text)
    status = Column(status_enum, nullable=False, default='scheduled')
    notes = Column(Text, nullable=True)
    created_at = Column(DateTime, default=datetime.datetime.utcnow)

    # Relación: La cita pertenece a una mascota
    pet = relationship("Pet", back_populates="appointments")
    
    # Relación: La cita pertenece a un veterinario
    veterinarian = relationship("Veterinarian", back_populates="appointments")
    
    # Relación: Una cita tiene UN historial médico
    medical_record = relationship("MedicalRecord", back_populates="appointment", uselist=False, cascade="all, delete-orphan")
    
    # Relación: Una cita tiene UNA factura
    invoice = relationship("Invoice", back_populates="appointment", uselist=False, cascade="all, delete-orphan")