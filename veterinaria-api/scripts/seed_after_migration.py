import sys
import os
import random
from datetime import datetime, timedelta

# --- Configuración de la ruta ---
project_root = os.path.abspath(os.path.join(os.path.dirname(__file__), '..'))
sys.path.insert(0, project_root)
# -------------------------------

from sqlalchemy.orm import sessionmaker
from sqlalchemy.exc import IntegrityError
from sqlalchemy.sql import func, text # Importamos text

from app.database import engine, Base
# Se importan TODOS los modelos
from app.models import (
    veterinarian, owner, pet, appointment, 
    medical_record, vaccine, vaccination_record, invoice
)
from app.schemas.invoice import InvoicePaymentStatus

# Se asignan clases de modelos
Veterinarian = veterinarian.Veterinarian
Owner = owner.Owner
Pet = pet.Pet
Appointment = appointment.Appointment
MedicalRecord = medical_record.MedicalRecord
Vaccine = vaccine.Vaccine
VaccinationRecord = vaccination_record.VaccinationRecord
Invoice = invoice.Invoice

# Configurar la sesión de la base de datos
Session = sessionmaker(bind=engine)
db = Session()

# --- Lógica de Migración 1 (Poblar Historial Médico) ---
def populate_historical_medical_records():
    print("M1-Seed: Buscando citas completadas SIN historial médico...")
    
    # 1. Citas 'completed'
    completed_apps = db.query(Appointment).filter(Appointment.status == 'completed').all()
    if not completed_apps:
        print("M1-Seed: No hay citas completadas. Saltando.")
        return 0

    # 2. Historiales que YA existen
    existing_record_ids = {r.appointment_id for r in db.query(MedicalRecord.appointment_id).all()}
    
    records_to_create = []
    for app in completed_apps:
        if app.appointment_id not in existing_record_ids:
            records_to_create.append(
                MedicalRecord(
                    appointment_id=app.appointment_id,
                    diagnosis='Diagnóstico histórico (generado por seeding)',
                    treatment='Tratamiento histórico (generado por seeding)',
                    prescription='N/A',
                    follow_up_required=False,
                    created_at=app.appointment_date # Usar fecha de la cita
                )
            )
            
    if records_to_create:
        db.bulk_save_objects(records_to_create)
        db.commit()
        print(f"M1-Seed: Creados {len(records_to_create)} historiales médicos.")
        return len(records_to_create)
    else:
        print("M1-Seed: Todos los historiales médicos ya estaban creados.")
        return 0

# --- Lógica de Migración 4 (Poblar Facturas) ---
def populate_historical_invoices():
    print("M4-Seed: Buscando citas completadas SIN factura...")
    
    # 1. Citas 'completed'
    completed_apps = db.query(Appointment).filter(Appointment.status == 'completed').all()
    if not completed_apps:
        print("M4-Seed: No hay citas completadas. Saltando.")
        return 0

    # 2. Facturas que YA existen
    existing_invoice_ids = {i.appointment_id for i in db.query(Invoice.appointment_id).all()}
    
    invoices_to_create = []
    invoice_counter = db.query(func.count(Invoice.invoice_id)).scalar() # Contador global
    
    for app in completed_apps:
        if app.appointment_id not in existing_invoice_ids:
            subtotal = round(random.uniform(50.0, 300.0), 2)
            tax_rate = 0.13
            tax = round(subtotal * tax_rate, 2)
            total = subtotal + tax
            status = 'paid' # Asumimos pagadas
            payment_date = app.appointment_date + timedelta(days=random.randint(1, 5))
            
            invoices_to_create.append(
                Invoice(
                    appointment_id=app.appointment_id,
                    invoice_number=f"INV-SEED-{invoice_counter:05d}",
                    issue_date=app.appointment_date.date(),
                    subtotal=subtotal,
                    tax_amount=tax,
                    total_amount=total,
                    payment_status=status,
                    payment_date=payment_date
                )
            )
            invoice_counter += 1
            
    if invoices_to_create:
        db.bulk_save_objects(invoices_to_create)
        db.commit()
        print(f"M4-Seed: Creadas {len(invoices_to_create)} facturas retroactivas.")
        return len(invoices_to_create)
    else:
        print("M4-Seed: Todas las facturas ya estaban creadas.")
        return 0

# --- Lógica de Migración 5 (Calcular Métricas) ---
def populate_historical_metrics():
    print("M5-Seed: Re-calculando métricas históricas...")
    
    pet_metrics_sql = """
    WITH PetMetrics AS (
        SELECT 
            pet_id,
            COUNT(appointment_id) AS visit_count,
            MAX(appointment_date) AS last_visit
        FROM appointments
        WHERE status = 'completed'
        GROUP BY pet_id
    )
    UPDATE pets
    SET 
        visit_count = COALESCE(pm.visit_count, 0),
        last_visit_date = pm.last_visit::date
    FROM PetMetrics pm
    WHERE pets.pet_id = pm.pet_id;
    """
    
    vet_metrics_sql = """
    WITH VetMetrics AS (
        SELECT
            veterinarian_id,
            COUNT(appointment_id) AS total_appts
        FROM appointments
        GROUP BY veterinarian_id
    )
    UPDATE veterinarians
    SET
        total_appointments = COALESCE(vm.total_appts, 0)
    FROM VetMetrics vm
    WHERE veterinarians.veterinarian_id = vm.veterinarian_id;
    """
    
    try:
        db.execute(text(pet_metrics_sql))
        db.execute(text(vet_metrics_sql))
        db.commit()
        print("M5-Seed: Métricas de 'pets' y 'veterinarians' actualizadas.")
    except Exception as e:
        db.rollback()
        print(f"M5-Seed: Error al actualizar métricas: {e}")

# --- Script Principal ---
def seed_data_post_migrations():
    print("Iniciando el proceso de seeding POST-MIGRACIONES...")
    
    try:
        # Se obtienen datos existentes
        pets = db.query(Pet).all()
        vets = db.query(Veterinarian).all()

        if not pets or not vets:
            print("Error: Se necesita data inicial (pets, vets) para este script.")
            print("Por favor, ejecute 'seed_initial.py' primero.")
            db.close()
            return

        # --- 1. Crear Vacunas (Catálogo) (Mig 2) ---
        print("M2-Seed: Creando catálogo de vacunas...")
        vaccines_to_create = [
            Vaccine(name='Rabia (Perros/Gatos)', manufacturer='BioVet', species_applicable='dog,cat'),
            Vaccine(name='Parvovirus Canino (CPV)', manufacturer='Zoetis', species_applicable='dog'),
            Vaccine(name='Moquillo Canino (CDV)', manufacturer='Zoetis', species_applicable='dog'),
            Vaccine(name='Trivalente Felina (FVRCP)', manufacturer='Merial', species_applicable='cat'),
            Vaccine(name='Leucemia Felina (FeLV)', manufacturer='Merial', species_applicable='cat'),
            Vaccine(name='Mixomatosis (Conejos)', manufacturer='BioVet', species_applicable='rabbit'),
        ]
        try:
            db.bulk_save_objects(vaccines_to_create)
            db.commit()
            print(f"M2-Seed: Creadas {len(vaccines_to_create)} vacunas (catálogo).")
        except IntegrityError:
            db.rollback()
            print("M2-Seed: Las vacunas (catálogo) ya parecen existir.")

        # --- 2. Crear Registros de Vacunación (Mig 2) ---
        print("M2-Seed: Creando registros de vacunación...")
        all_vaccines = db.query(Vaccine).all()
        vaccination_records_to_create = []
        
        for p in random.sample(pets, k=len(pets) // 2):
            for _ in range(random.randint(1, 2)):
                
                spec_vaccines = [v for v in all_vaccines if p.species in v.species_applicable]
                
                if not spec_vaccines:
                    continue
                
                chosen_vaccine = random.choice(spec_vaccines)
                vax_date = datetime.now().date() - timedelta(days=random.randint(30, 500))
                
                vaccination_records_to_create.append(
                    VaccinationRecord(
                        pet_id=p.pet_id,
                        vaccine_id=chosen_vaccine.vaccine_id,
                        vaccination_date=vax_date,
                        next_dose_date=vax_date + timedelta(days=365),
                        veterinarian_id=random.choice(vets).veterinarian_id,
                        batch_number=f"B{random.randint(1000, 9000)}"
                    )
                )
                
        if vaccination_records_to_create:
            db.bulk_save_objects(vaccination_records_to_create)
            db.commit()
            print(f"M2-Seed: Creados {len(vaccination_records_to_create)} registros de vacunación.")
        else:
            db.rollback()
            print("M2-Seed: No se crearon nuevos registros de vacunación.")

        # --- 3. Ejecutar Lógica de Migraciones de Datos ---
        populate_historical_medical_records() # M1
        populate_historical_invoices()         # M4
        populate_historical_metrics()          # M5

        print("--- Proceso de Seeding POST-MIGRACIONES completado ---")
    
    except Exception as e:
        print(f"Error durante el seeding post-migraciones: {e}")
        db.rollback()
    finally:
        db.close()

if __name__ == "__main__":
    seed_data_post_migrations()