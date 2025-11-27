import os
import redis.asyncio as redis
from fastapi import FastAPI, Depends, HTTPException
from fastapi_limiter import FastAPILimiter
from fastapi_limiter.depends import RateLimiter

from .database import engine
from .models import veterinarian, owner, pet, appointment, medical_record, vaccine, vaccination_record, invoice
# --- IMPORTAR MODELO USER (Ejercicio 10) ---
from .models import user as user_model

# --- IMPORTAR ROUTERS ---
from .routers import (
    veterinarian, 
    owner, 
    pet, 
    appointment as appointment_router,
    medical_record, 
    vaccination,     
    invoice,        
    report          
)
# --- IMPORTAR ROUTER Y DEPENDENCIA DE AUTH (Ejercicio 10) ---
from .routers import auth as auth_router
from .auth import get_current_active_user

app = FastAPI(
    title="Sistema de Gestión de Clínica Veterinaria",
    version="1.0.0",
    description="API para la gestión de veterinarios, dueños, mascotas y citas."
)

# --- CONFIGURACIÓN DE RATE LIMITER (Ejercicio 10) ---
@app.on_event("startup")
async def startup():
    redis_url = os.getenv("REDIS_URL", "redis://localhost:6379")
    try:
        r = await redis.from_url(redis_url, encoding="utf-8", decode_responses=True)
        await r.ping()
        await FastAPILimiter.init(r)
        print("Conectado a Redis y FastAPILimiter inicializado.")
    except Exception as e:
        print(f"Error al conectar con Redis: {e}")

# --- Dependencia de autenticación global (Para tomar en cuenta, segun lo que vi) ---
# Si se quisiera proteger TODA la API, se podría añadir esto:
# app = FastAPI(dependencies=[Depends(get_current_active_user)])
# Pero considero que ahorita es mejor hacerlo por router:

@app.get("/", tags=["Root"])
def read_root():
    return {"message": "Bienvenido a la API de la Clínica Veterinaria v1.0"}

# --- ROUTER DE AUTENTICACIÓN (Ejercicio 10) ---
# Rutas públicas (login, sign-up, etc.)
# Se aplica rate limiting para evitar ataques de fuerza bruta.
app.include_router(
    auth_router.router, 
    prefix="/auth", 
    tags=["Authentication"],
    dependencies=[Depends(RateLimiter(times=10, minutes=1))] # 10 peticiones por minuto
)

# --- RUTAS PROTEGIDAS (Ejercicio 10) ---
# Creamos una dependencia común de autenticación
auth_dependency = Depends(get_current_active_user)

# INCLUIR ROUTERS v1.0 (Ahora protegidos)
app.include_router(veterinarian.router, prefix="/veterinarians", tags=["Veterinarians"], dependencies=[auth_dependency])
app.include_router(owner.router, prefix="/owners", tags=["Owners"], dependencies=[auth_dependency])
app.include_router(pet.router, prefix="/pets", tags=["Pets"], dependencies=[auth_dependency])
app.include_router(appointment_router.router, prefix="/appointments", tags=["Appointments"], dependencies=[auth_dependency])

# INCLUIR ROUTERS (Post-Migraciones) (Ahora protegidos)
app.include_router(medical_record.router, prefix="/medical-records", tags=["Medical Records"], dependencies=[auth_dependency])
app.include_router(vaccination.router, prefix="", tags=["Vaccines", "Vaccination Records"], dependencies=[auth_dependency])
app.include_router(invoice.router, prefix="/invoices", tags=["Invoices"], dependencies=[auth_dependency])
app.include_router(report.router, prefix="/reports", tags=["Reports"], dependencies=[auth_dependency])