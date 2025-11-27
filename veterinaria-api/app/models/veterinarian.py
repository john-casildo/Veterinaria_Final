from sqlalchemy import Column, Integer, String, Date, Boolean, Enum, Numeric
from sqlalchemy.orm import relationship
from ..database import Base

class Veterinarian(Base):
    __tablename__ = "veterinarians"

    veterinarian_id = Column(Integer, primary_key=True, index=True)
    license_number = Column(String(50), unique=True, index=True, nullable=False)
    first_name = Column(String(100), nullable=False)
    last_name = Column(String(100), nullable=False)
    email = Column(String(255), unique=True, index=True, nullable=False)
    phone = Column(String(128))
    specialization = Column(String(200))
    hire_date = Column(Date)
    is_active = Column(Boolean, default=True)
    
    consultation_fee = Column(Numeric(8, 2), nullable=True) # Opcional, puede ser un default
    rating = Column(Numeric(3, 2), nullable=True)
    total_appointments = Column(Integer, default=0)

    # Relación: Un veterinario puede tener muchas citas
    appointments = relationship("Appointment", back_populates="veterinarian")
    
    # Relación: Un veterinario puede aplicar muchas vacunas
    vaccination_records = relationship("VaccinationRecord", back_populates="veterinarian")