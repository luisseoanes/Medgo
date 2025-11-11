# app/deps.py
from fastapi import Depends, HTTPException, status
from sqlalchemy.orm import Session
from .database import SessionLocal
from jose import JWTError, jwt
from . import models, schemas, auth
import os
from dotenv import load_dotenv

load_dotenv()
SECRET_KEY = os.getenv("SECRET_KEY")
ALGORITHM = os.getenv("ALGORITHM", "HS256")

def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

def get_current_user(token: str = Depends(lambda: None), db: Session = Depends(get_db)):
    # token dependency replaced in router with OAuth2 scheme; we'll define a helper below.
    raise RuntimeError("No direct use. Use get_current_user_oauth2 in routes")
