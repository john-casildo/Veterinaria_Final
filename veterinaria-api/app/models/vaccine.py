from sqlalchemy import Column, Integer, String
from sqlalchemy.orm import relationship
from ..database import Base

class Vaccine(Base):
    __tablename__ = "vaccines"

    vaccine_id = Column(Integer, primary_key=True, index=True)
    name = Column(String(200), nullable=False)
    manufacturer = Column(String(200))
    species_applicable = Column(String(100))

    # Relación: Una vacuna puede estar en muchos registros
    vaccination_records = relationship("VaccinationRecord", back_populates="vaccine")