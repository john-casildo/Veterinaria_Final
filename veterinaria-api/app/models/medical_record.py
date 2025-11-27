from sqlalchemy import Column, Integer, Text, Boolean, DateTime, ForeignKey
from sqlalchemy.orm import relationship
from ..database import Base
import datetime

class MedicalRecord(Base):
    __tablename__ = "medical_records"

    record_id = Column(Integer, primary_key=True, index=True)
    
    # Clave foránea (FK) que apunta a la cita
    # Hacemos que sea única, ya que una cita solo puede tener UN historial médico
    appointment_id = Column(Integer, ForeignKey("appointments.appointment_id"), unique=True, nullable=False)
    
    diagnosis = Column(Text, nullable=False)
    treatment = Column(Text, nullable=False)
    prescription = Column(Text, nullable=True) # Puede ser nulo
    follow_up_required = Column(Boolean, default=False)
    created_at = Column(DateTime, default=datetime.datetime.utcnow)

    # Relación: Un historial pertenece a UNA cita
    appointment = relationship("Appointment", back_populates="medical_record")