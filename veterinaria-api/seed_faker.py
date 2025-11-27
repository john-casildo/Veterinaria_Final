import random
from datetime import datetime, timedelta
from faker import Faker
from sqlalchemy.orm import Session
from app.database import SessionLocal, engine, Base
from app.models.user import User
from app.models.veterinarian import Veterinarian
from app.models.owner import Owner
from app.models.pet import Pet
from app.models.vaccine import Vaccine
from app.models.appointment import Appointment
from app.models.medical_record import MedicalRecord
from app.models.vaccination_record import VaccinationRecord
from app.models.invoice import Invoice
from app.auth import get_password_hash

fake = Faker()

def create_users(db: Session, n=10):
    users = []
    print(f"Creating {n} users...")
    for _ in range(n):
        user = User(
            email=fake.unique.email(),
            hashed_password=get_password_hash("password123"),
            is_active=True
        )
        users.append(user)
    db.add_all(users)
    db.commit()
    print(f"{n} Users created.")

def create_veterinarians(db: Session, n=5):
    vets = []
    print(f"Creating {n} veterinarians...")
    for _ in range(n):
        vet = Veterinarian(
            license_number=fake.unique.bothify(text='VET-#####'),
            first_name=fake.first_name(),
            last_name=fake.last_name(),
            email=fake.unique.email(),
            phone=fake.phone_number()[:15],
            specialization=fake.job(),
            hire_date=fake.date_between(start_date='-5y', end_date='today'),
            is_active=True,
            consultation_fee=round(random.uniform(50.0, 200.0), 2),
            rating=round(random.uniform(1.0, 5.0), 2),
            total_appointments=0
        )
        vets.append(vet)
    db.add_all(vets)
    db.commit()
    # Refresh to get IDs
    for vet in vets:
        db.refresh(vet)
    print(f"{n} Veterinarians created.")
    return vets

def create_owners(db: Session, n=20):
    owners = []
    print(f"Creating {n} owners...")
    payment_methods = ['cash', 'credit', 'debit', 'insurance']
    for _ in range(n):
        owner = Owner(
            first_name=fake.first_name(),
            last_name=fake.last_name(),
            email=fake.unique.email(),
            phone=fake.phone_number()[:20],
            address=fake.address(),
            registration_date=fake.date_time_between(start_date='-2y', end_date='now'),
            emergency_contact=fake.phone_number()[:20],
            preferred_payment_method=random.choice(payment_methods)
        )
        owners.append(owner)
    db.add_all(owners)
    db.commit()
    # Refresh to get IDs
    for owner in owners:
        db.refresh(owner)
    print(f"{n} Owners created.")
    return owners

def create_pets(db: Session, owners, n=30):
    pets = []
    print(f"Creating {n} pets...")
    species_list = ['dog', 'cat', 'bird', 'rabbit', 'other']
    for _ in range(n):
        owner = random.choice(owners)
        pet = Pet(
            name=fake.first_name(),
            species=random.choice(species_list),
            breed=fake.word(),
            birth_date=fake.date_between(start_date='-10y', end_date='-1y'),
            weight=round(random.uniform(1.0, 50.0), 2),
            microchip_number=fake.unique.bothify(text='MC-#########'),
            is_neutered=fake.boolean(),
            blood_type=random.choice(['A', 'B', 'AB']),
            last_visit_date=fake.date_between(start_date='-1y', end_date='today'),
            visit_count=random.randint(0, 10),
            owner_id=owner.owner_id,
            registration_date=fake.date_time_between(start_date='-2y', end_date='now')
        )
        pets.append(pet)
    db.add_all(pets)
    db.commit()
    # Refresh to get IDs
    for pet in pets:
        db.refresh(pet)
    print(f"{n} Pets created.")
    return pets

def create_vaccines(db: Session, n=5):
    vaccines = []
    print(f"Creating {n} vaccines...")
    for _ in range(n):
        vaccine = Vaccine(
            name=fake.word().capitalize() + " Vaccine",
            manufacturer=fake.company(),
            species_applicable=random.choice(['dog', 'cat', 'all'])
        )
        vaccines.append(vaccine)
    db.add_all(vaccines)
    db.commit()
    # Refresh to get IDs
    for vaccine in vaccines:
        db.refresh(vaccine)
    print(f"{n} Vaccines created.")
    return vaccines

def create_appointments(db: Session, pets, vets, n=40):
    appointments = []
    print(f"Creating {n} appointments...")
    statuses = ['scheduled', 'completed', 'cancelled', 'no_show']
    for _ in range(n):
        pet = random.choice(pets)
        vet = random.choice(vets)
        appt_date = fake.date_time_between(start_date='-1y', end_date='+1y')
        status = random.choice(statuses)
        
        appt = Appointment(
            pet_id=pet.pet_id,
            veterinarian_id=vet.veterinarian_id,
            appointment_date=appt_date,
            reason=fake.sentence(),
            status=status,
            notes=fake.text(),
            created_at=fake.date_time_between(start_date='-2y', end_date='now')
        )
        appointments.append(appt)
    db.add_all(appointments)
    db.commit()
    # Refresh to get IDs
    for appt in appointments:
        db.refresh(appt)
    print(f"{n} Appointments created.")
    return appointments

def create_medical_records(db: Session, appointments):
    records = []
    # Only create records for completed appointments
    completed_appts = [a for a in appointments if a.status == 'completed']
    print(f"Creating medical records for {len(completed_appts)} completed appointments...")
    
    for appt in completed_appts:
        record = MedicalRecord(
            appointment_id=appt.appointment_id,
            diagnosis=fake.sentence(),
            treatment=fake.sentence(),
            prescription=fake.sentence(),
            follow_up_required=fake.boolean(),
            created_at=datetime.utcnow()
        )
        records.append(record)
    db.add_all(records)
    db.commit()
    print(f"{len(records)} Medical Records created.")

def create_invoices(db: Session, appointments):
    invoices = []
    # Create invoices for appointments that are completed
    completed_appts = [a for a in appointments if a.status == 'completed']
    print(f"Creating invoices for {len(completed_appts)} completed appointments...")
    
    payment_statuses = ['pending', 'partial', 'paid', 'overdue']
    
    for appt in completed_appts:
        subtotal = round(random.uniform(50.0, 500.0), 2)
        tax = round(subtotal * 0.15, 2)
        total = subtotal + tax
        
        invoice = Invoice(
            appointment_id=appt.appointment_id,
            invoice_number=fake.unique.bothify(text='INV-#######'),
            issue_date=appt.appointment_date.date(),
            subtotal=subtotal,
            tax_amount=tax,
            total_amount=total,
            payment_status=random.choice(payment_statuses),
            payment_date=fake.date_time_between(start_date=appt.appointment_date, end_date='now') if random.choice([True, False]) else None
        )
        invoices.append(invoice)
    db.add_all(invoices)
    db.commit()
    print(f"{len(invoices)} Invoices created.")

def create_vaccination_records(db: Session, pets, vaccines, vets, n=20):
    records = []
    print(f"Creating {n} vaccination records...")
    for _ in range(n):
        pet = random.choice(pets)
        vaccine = random.choice(vaccines)
        vet = random.choice(vets)
        vac_date = fake.date_between(start_date='-1y', end_date='today')
        
        record = VaccinationRecord(
            pet_id=pet.pet_id,
            vaccine_id=vaccine.vaccine_id,
            vaccination_date=vac_date,
            next_dose_date=vac_date + timedelta(days=365),
            veterinarian_id=vet.veterinarian_id,
            batch_number=fake.bothify(text='BATCH-####')
        )
        records.append(record)
    db.add_all(records)
    db.commit()
    print(f"{n} Vaccination Records created.")

def main():
    db = SessionLocal()
    try:
        print("Starting seed process...")
        create_users(db)
        vets = create_veterinarians(db)
        owners = create_owners(db)
        pets = create_pets(db, owners)
        vaccines = create_vaccines(db)
        appointments = create_appointments(db, pets, vets)
        create_medical_records(db, appointments)
        create_invoices(db, appointments)
        create_vaccination_records(db, pets, vaccines, vets)
        print("Seeding completed successfully!")
    except Exception as e:
        print(f"An error occurred: {e}")
        db.rollback()
    finally:
        db.close()

if __name__ == "__main__":
    main()
