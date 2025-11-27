from sqlalchemy import Column, Integer, String, Text, DateTime, Enum
from sqlalchemy.orm import relationship
from ..database import Base
import datetime

    # Define el Enum para 'preferred_payment_method'
payment_method_enum = Enum('cash', 'credit', 'debit', 'insurance', name='payment_method_enum', create_type=False)

class Owner(Base):
    __tablename__ = "owners"

    owner_id = Column(Integer, primary_key=True, index=True)
    first_name = Column(String(100), nullable=False)
    last_name = Column(String(100), nullable=False)
    email = Column(String(255), unique=True, index=True, nullable=False)
    phone = Column(String(20))
    address = Column(Text)
    registration_date = Column(DateTime, default=datetime.datetime.utcnow)
    emergency_contact = Column(String(20), nullable=True)
    preferred_payment_method = Column(payment_method_enum, nullable=True)

    # Relación: Un dueño puede tener muchas mascotas
    pets = relationship("Pet", back_populates="owner")
    