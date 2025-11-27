import os
from datetime import datetime, timedelta
from typing import Optional
from fastapi import Depends, HTTPException, status
from fastapi.security import OAuth2PasswordBearer
from jose import JWTError, jwt
from passlib.context import CryptContext
from sqlalchemy.orm import Session

from .database import get_db
from .models import user as user_model
from .schemas import user as user_schema

# --- Configuración de Seguridad ---

# Se usan variables de entorno para esto (más seguro)
SECRET_KEY = os.getenv("SECRET_KEY", "un_secreto_muy_dificil_de_adivinar_0123456789")
ALGORITHM = "HS256"
ACCESS_TOKEN_EXPIRE_MINUTES = 60 # El token expira en 60 minutos

# --- Contexto de Hashing ---
pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")

# --- Esquema OAuth2 ---
# Le dice a FastAPI qué endpoint (URL) usará para obtener el token
oauth2_scheme = OAuth2PasswordBearer(tokenUrl="/auth/login")


# --- Funciones de Contraseña ---
def verify_password(plain_password: str, hashed_password: str) -> bool:
    """Verifica una contraseña plana contra un hash."""
    return pwd_context.verify(plain_password, hashed_password)

def get_password_hash(password: str) -> str:
    """Genera un hash para una contraseña."""
    return pwd_context.hash(password)


# --- Funciones de Token (JWT) ---
def create_access_token(data: dict, expires_delta: Optional[timedelta] = None) -> str:
    """Crea un nuevo token de acceso JWT."""
    to_encode = data.copy()
    if expires_delta:
        expire = datetime.utcnow() + expires_delta
    else:
        expire = datetime.utcnow() + timedelta(minutes=ACCESS_TOKEN_EXPIRE_MINUTES)
    
    to_encode.update({"exp": expire})
    encoded_jwt = jwt.encode(to_encode, SECRET_KEY, algorithm=ALGORITHM)
    return encoded_jwt


# --- Dependencia de Usuario (Para proteger rutas) ---

def get_user(db: Session, email: str) -> Optional[user_model.User]:
    """Obtiene un usuario de la BD por su email."""
    return db.query(user_model.User).filter(user_model.User.email == email).first()

async def get_current_user(token: str = Depends(oauth2_scheme), db: Session = Depends(get_db)) -> user_model.User:
    """
    Dependencia para obtener el usuario actual basado en el token.
    Esto es lo que usaremos para proteger nuestras rutas.
    """
    credentials_exception = HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED,
        detail="Could not validate credentials",
        headers={"WWW-Authenticate": "Bearer"},
    )
    
    try:
        # Decodifica el token
        payload = jwt.decode(token, SECRET_KEY, algorithms=[ALGORITHM])
        email: str = payload.get("sub")
        if email is None:
            raise credentials_exception
        token_data = user_schema.TokenData(email=email)
    except JWTError:
        raise credentials_exception
    
    # Busca el usuario en la BD
    user = get_user(db, email=token_data.email)
    if user is None or not user.is_active:
        raise credentials_exception
        
    return user

async def get_current_active_user(current_user: user_model.User = Depends(get_current_user)) -> user_model.User:
    """
    Dependencia extra por si quisiéramos verificar 'is_active' (ya lo hacemos arriba,
    pero es buena práctica tenerla separada si la lógica crece).
    """
    if not current_user.is_active:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Inactive user")
    return current_user