from sqlalchemy import Column, Integer, String, Date, ForeignKey
from sqlalchemy.orm import relationship
from ..database import Base

class VaccinationRecord(Base):
    __tablename__ = "vaccination_records"

    vaccination_id = Column(Integer, primary_key=True, index=True)
    
    pet_id = Column(Integer, ForeignKey("pets.pet_id"), nullable=False)
    vaccine_id = Column(Integer, ForeignKey("vaccines.vaccine_id"), nullable=False)
    vaccination_date = Column(Date, nullable=False)
    next_dose_date = Column(Date, nullable=True) # Puede ser nulo
    veterinarian_id = Column(Integer, ForeignKey("veterinarians.veterinarian_id"), nullable=False)
    batch_number = Column(String(50))

    # Relación: El registro pertenece a una mascota
    pet = relationship("Pet", back_populates="vaccination_records")
    
    # Relación: El registro usa una vacuna
    vaccine = relationship("Vaccine", back_populates="vaccination_records")
    
    # Relación: El registro fue aplicado por un veterinario
    veterinarian = relationship("Veterinarian", back_populates="vaccination_records")