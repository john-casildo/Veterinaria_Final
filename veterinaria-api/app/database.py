import os
from sqlalchemy import create_engine
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker
from dotenv import load_dotenv

# Cargar variables de entorno (aunque en Docker las pasamos directo)
load_dotenv()

# Leemos la URL de la base de datos desde la variable de entorno
# Usamos un valor default por si no está en Docker (ej. para pruebas locales)
DATABASE_URL = os.getenv("DATABASE_URL", "postgresql://postgres:amigo123@localhost:5436/vet_clinic_db")

# Creamos el "motor" de SQLAlchemy
# connect_args solo es necesario para SQLite, lo quitamos para Postgres
engine = create_engine(DATABASE_URL)

# Creamos una fábrica de sesiones (SessionLocal)
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

# Creamos una clase Base para nuestros modelos declarativos
Base = declarative_base()

# Función de utilidad para obtener una sesión de BD en los endpoints
def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()