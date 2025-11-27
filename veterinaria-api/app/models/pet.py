from sqlalchemy import Column, Integer, String, Date, Enum, Numeric, ForeignKey, DateTime, Boolean
from sqlalchemy.orm import relationship
from ..database import Base
import datetime

# Definimos el Enum para 'species'
species_enum = Enum('dog', 'cat', 'bird', 'rabbit', 'other', name='pet_species_enum')

class Pet(Base):
    __tablename__ = "pets"

    pet_id = Column(Integer, primary_key=True, index=True)
    name = Column(String(100), nullable=False)
    species = Column(species_enum, nullable=False)
    breed = Column(String(100))
    birth_date = Column(Date, nullable=True)
    weight = Column(Numeric(6, 2))
    microchip_number = Column(String(50), unique=True, nullable=True, index=True)
    is_neutered = Column(Boolean, default=False)
    blood_type = Column(String(10), nullable=True)
    last_visit_date = Column(Date, nullable=True)
    visit_count = Column(Integer, default=0)
    
    # Clave foránea que apunta a la tabla 'owners'
    owner_id = Column(Integer, ForeignKey("owners.owner_id"), nullable=False)
    
    registration_date = Column(DateTime, default=datetime.datetime.utcnow)

    # Relación: Una mascota pertenece a un dueño
    owner = relationship("Owner", back_populates="pets")
    
    # Relación: Una mascota puede tener muchas citas
    appointments = relationship("Appointment", back_populates="pet")
    
    # Relación: Una mascota puede tener muchos registros de vacunación
    vaccination_records = relationship("VaccinationRecord", back_populates="pet")
    
