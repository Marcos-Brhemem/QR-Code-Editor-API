from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from passlib.hash import bcrypt
from jose import jwt
import os
from datetime import datetime, timedelta

from .database import get_db
from .models import User
from .schemas import UserCreate, UserLogin

router = APIRouter(prefix="/auth")

SECRET = os.getenv("SECRET_KEY")
ALGO = os.getenv("ALGORITHM")
EXPIRE = int(os.getenv("ACCESS_TOKEN_EXPIRE_MINUTES"))

def create_token(data: dict):
    to_encode = data.copy()
    expire = datetime.utcnow() + timedelta(minutes=EXPIRE)
    to_encode.update({"exp": expire})
    return jwt.encode(to_encode, SECRET, algorithm=ALGO)


@router.post("/signup")
def signup(user: UserCreate, db: Session = Depends(get_db)):
    exists = db.query(User).filter(User.email == user.email).first()
    if exists:
        raise HTTPException(400, "Email já cadastrado")

    hashed = bcrypt.hash(user.password)
    new_user = User(email=user.email, password=hashed)
    db.add(new_user)
    db.commit()
    db.refresh(new_user)

    return {"message": "Usuário criado com sucesso!"}


@router.post("/login")
def login(user: UserLogin, db: Session = Depends(get_db)):
    db_user = db.query(User).filter(User.email == user.email).first()

    if not db_user or not bcrypt.verify(user.password, db_user.password):
        raise HTTPException(400, "Credenciais inválidas")

    token = create_token({"sub": db_user.email})

    return {"access_token": token, "token_type": "bearer"}
