import sys
import os
import random
from datetime import datetime, timedelta

# --- Configuración de la ruta ---
# Esto es crucial para que el script pueda encontrar los módulos 'app'
# Sube un nivel (de 'scripts' a la raíz 'veterinaria-api') y añade 'app'
project_root = os.path.abspath(os.path.join(os.path.dirname(__file__), '..'))
sys.path.insert(0, project_root)
# -------------------------------

from sqlalchemy.orm import sessionmaker
from sqlalchemy.exc import IntegrityError

from app.database import engine, Base

# --- IMPORTACIONES CORREGIDAS LUEGO DE AGREGAR ---
# Ahora se importan TODOS los modelos para que SQLAlchemy
# pueda construir las relaciones correctamente.
from app.models import (
    veterinarian, owner, pet, appointment, 
    medical_record, vaccine, vaccination_record, invoice
)
# -------------------------------


# Se importan las clases de los modelos que SÍ vamos a usar
Veterinarian = veterinarian.Veterinarian
Owner = owner.Owner
Pet = pet.Pet
Appointment = appointment.Appointment
PetSpecies = pet.species_enum # El tipo Enum
AppointmentStatus = appointment.status_enum # El tipo Enum

# (No se necesitan asignar los otros modelos a variables, 
#  con importarlos arriba es suficiente para SQLAlchemy)

# Configurar la sesión de la base de datos
Session = sessionmaker(bind=engine)
db = Session()

# --- Listas de datos de prueba ---
first_names = ["Carlos", "Ana", "Miguel", "Sofía", "Juan", "María", "Diego", "Lucía", "Pedro", "Elena", "Santiago", "Valentina", "Luis", "Camila", "Javier", "Isabella", "Andrés", "Gabriela", "Fernando", "Laura"]
last_names = ["González", "Rodríguez", "Pérez", "Sánchez", "Martínez", "Gómez", "Díaz", "Hernández", "Vázquez", "Moreno", "Jiménez", "Ruiz", "Silva", "Navarro", "Torres", "Ramírez", "Flores", "Acosta", "Benítez", "Medina"]
pet_names = ["Max", "Bella", "Charlie", "Lucy", "Cooper", "Luna", "Rocky", "Daisy", "Buddy", "Lola", "Duke", "Sadie", "Bear", "Molly", "Zeus", "Bailey", "Leo", "Coco", "Toby", "Ruby"]
breeds_dog = ["Labrador", "Pastor Alemán", "Bulldog", "Golden Retriever", "Poodle", "Beagle", "Boxer", "Dachshund"]
breeds_cat = ["Siamés", "Persa", "Maine Coon", "Ragdoll", "Bengalí", "Sphynx"]
breeds_bird = ["Canario", "Periquito", "Loro"]
breeds_rabbit = ["Holandés Enano", "Cabeza de León"]
reasons = ["Chequeo general", "Vacunación", "Herida leve", "Problemas digestivos", "Revisión dental", "Control de pulgas", "No come bien"]

def get_random_item(items):
    return random.choice(items)

def create_random_date(start_year=2020):
    return datetime.now() - timedelta(days=random.randint(1, (datetime.now().year - start_year) * 365))

def seed_data():
    print("Iniciando el proceso de seeding...")
    
    # Vaciar tablas para evitar duplicados (opcional, pero bueno para pruebas)
    # db.query(Appointment).delete()
    # db.query(Pet).delete()
    # db.query(Owner).delete()
    # db.query(Veterinarian).delete()
    # db.commit()
    # print("Tablas v1.0 limpiadas.")

    # --- 1. Crear Veterinarios (10) ---
    vets = []
    specializations = ["Cirugía", "Dermatología", "Cardiología", "Medicina Interna", "Oncología", "Animales Exóticos"]
    for i in range(10):
        fn = get_random_item(first_names)
        ln = get_random_item(last_names)
        vet = Veterinarian(
            license_number=f"VET-{1000 + i}",
            first_name=fn,
            last_name=ln,
            email=f"vet{i+1}@clinic.com",
            phone=f"555-010{i}",
            specialization=get_random_item(specializations),
            hire_date=create_random_date(2018),
            is_active=True
        )
        vets.append(vet)
    
    try:
        db.add_all(vets)
        db.commit()
        print(f"Creados {len(vets)} veterinarios.")
    except IntegrityError:
        db.rollback()
        print("Error de integridad. ¿Quizás los veterinarios ya existían?")
        # Cargar los veterinarios existentes si falló la creación
        vets = db.query(Veterinarian).all()
        if not vets:
            print("Error fatal: No se pudieron crear ni cargar veterinarios.")
            return

    # --- 2. Crear Dueños (20) ---
    owners = []
    for i in range(20):
        fn = get_random_item(first_names)
        ln = get_random_item(last_names)
        owner = Owner(
            first_name=fn,
            last_name=ln,
            email=f"owner{i+1}@mail.com",
            phone=f"555-020{i}",
            address=f"Calle Falsa 123, Ciudad {i+1}",
            registration_date=create_random_date()
        )
        owners.append(owner)

    try:
        db.add_all(owners)
        db.commit()
        print(f"Creados {len(owners)} dueños.")
    except IntegrityError:
        db.rollback()
        print("Error de integridad. ¿Quizás los dueños ya existían?")
        owners = db.query(Owner).all()
        if not owners:
            print("Error fatal: No se pudieron crear ni cargar dueños.")
            return

    # --- 3. Crear Mascotas (30) ---
    pets = []
    species_options = list(PetSpecies.enums)
    for i in range(30):
        specie = get_random_item(species_options)
        breed = "N/A"
        if specie == 'dog':
            breed = get_random_item(breeds_dog)
        elif specie == 'cat':
            breed = get_random_item(breeds_cat)
        elif specie == 'bird':
            breed = get_random_item(breeds_bird)
        elif specie == 'rabbit':
            breed = get_random_item(breeds_rabbit)

        pet = Pet(
            name=get_random_item(pet_names),
            species=specie,
            breed=breed,
            birth_date=create_random_date(2015),
            weight=round(random.uniform(1.0, 40.0), 2),
            owner_id=get_random_item(owners).owner_id,
            registration_date=create_random_date()
        )
        pets.append(pet)
    
    try:
        db.add_all(pets)
        db.commit()
        print(f"Creadas {len(pets)} mascotas.")
    except IntegrityError:
        db.rollback()
        print("Error de integridad. ¿Quizás las mascotas ya existían?")
        pets = db.query(Pet).all()
        if not pets:
            print("Error fatal: No se pudieron crear ni cargar mascotas.")
            return
            
    # --- 4. Crear Citas (50) ---
    appointments = []
    status_options = list(AppointmentStatus.enums)
    for i in range(50):
        # Fechas futuras y pasadas
        date = datetime.now() + timedelta(days=random.randint(-100, 30))
        
        app = Appointment(
            pet_id=get_random_item(pets).pet_id,
            veterinarian_id=get_random_item(vets).veterinarian_id,
            appointment_date=date,
            reason=get_random_item(reasons),
            status=get_random_item(status_options),
            notes=f"Notas de la cita {i+1}." if random.random() > 0.5 else None
        )
        appointments.append(app)
        
    try:
        db.add_all(appointments)
        db.commit()
        print(f"Creadas {len(appointments)} citas.")
    except IntegrityError:
        db.rollback()
        print("Error de integridad al crear citas.")

    print("--- Proceso de Seeding v1.0 completado ---")
    db.close()

if __name__ == "__main__":
    # Esto permite que el script se ejecute directamente
    seed_data()