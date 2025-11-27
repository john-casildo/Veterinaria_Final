from pydantic import BaseModel
from typing import List
from datetime import date

# Schema para la alerta de vacunación
class VaccinationAlert(BaseModel):
    pet_name: str
    vaccine_name: str
    next_dose_date: date

    class Config:
        from_attributes = True
        
# Schema para el reporte mensual de veterinarios
# Se creo por un Error 500 en /reports/vaccination-alerts