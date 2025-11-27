import random
import string
from fastapi import APIRouter, Depends, HTTPException, status
from fastapi.security import OAuth2PasswordRequestForm
from sqlalchemy.orm import Session
from datetime import timedelta

from ..database import get_db
from ..schemas import user as user_schema
from ..models import user as user_model
from .. import auth

router = APIRouter()

@router.post("/sign-up", response_model=user_schema.User, status_code=status.HTTP_201_CREATED)
async def sign_up(user: user_schema.UserCreate, db: Session = Depends(get_db)):
    """Crea un nuevo usuario en la base de datos."""
    db_user = auth.get_user(db, email=user.email)
    if db_user:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Email already registered")
        
    hashed_password = auth.get_password_hash(user.password)
    new_user = user_model.User(email=user.email, hashed_password=hashed_password)
    
    db.add(new_user)
    db.commit()
    db.refresh(new_user)
    return new_user

@router.post("/login", response_model=user_schema.Token)
async def login_for_access_token(form_data: OAuth2PasswordRequestForm = Depends(), db: Session = Depends(get_db)):
    """
    Procesa el formulario de login y retorna un token JWT.
    FastAPI usa OAuth2PasswordRequestForm para recibir 'username' y 'password'.
    """
    user = auth.get_user(db, email=form_data.username) # 'username' es el email
    
    if not user or not auth.verify_password(form_data.password, user.hashed_password):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Incorrect email or password",
            headers={"WWW-Authenticate": "Bearer"},
        )
        
    access_token_expires = timedelta(minutes=auth.ACCESS_TOKEN_EXPIRE_MINUTES)
    access_token = auth.create_access_token(
        data={"sub": user.email}, expires_delta=access_token_expires
    )
    
    return {"access_token": access_token, "token_type": "bearer"}

@router.post("/logout")
async def logout():
    """
    Endpoint de logout. Para JWT, el logout real es del lado del cliente
    (borrando el token). Este endpoint es más simbólico.
    """
    # En un sistema stateful, aquí se invalidaría el token/sesión en la BD.
    # Para JWT (stateless), el cliente simplemente debe borrar el token.
    return {"message": "Logout successful. Please delete your token on the client side."}

@router.post("/recover-password")
async def recover_password(recovery_data: user_schema.PasswordRecovery, db: Session = Depends(get_db)):
    """
    Recupera la contraseña. Genera una nueva, la actualiza en la BD
    y la imprime en la consola de la API.
    """
    user = auth.get_user(db, email=recovery_data.email)
    if not user:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="User with this email not found")
        
    # Genera una contraseña aleatoria de 10 caracteres
    new_password = ''.join(random.choices(string.ascii_letters + string.digits, k=10))
    
    user.hashed_password = auth.get_password_hash(new_password)
    
    db.commit()
    
    # --- IMPRIME EN LA CONSOLA DEL SERVIDOR ---
    print("="*50)
    print(f"RECUPERACIÓN DE CONTRASEÑA para: {user.email}")
    print(f"Nueva Contraseña Temporal: {new_password}")
    print("="*50)
    
    return {"message": "A new temporary password has been generated. Check the API server console."}