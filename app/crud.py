# app/crud.py
from sqlalchemy.orm import Session
from . import models, schemas, auth
from typing import Optional

# Usuarios
def get_user_by_email(db: Session, email: str) -> Optional[models.User]:
    return db.query(models.User).filter(models.User.email == email).first()

def create_user(db: Session, user: schemas.UserCreate) -> models.User:
    hashed = auth.get_password_hash(user.password)
    db_user = models.User(email=user.email, hashed_password=hashed, full_name=user.full_name)
    db.add(db_user)
    db.commit()
    db.refresh(db_user)
    return db_user

def authenticate_user(db: Session, email: str, password: str):
    user = get_user_by_email(db, email)
    if not user:
        return None
    if not auth.verify_password(password, user.hashed_password):
        return None
    return user

# Eventos
def create_event(db: Session, event: schemas.EventCreate, creator_id: int | None = None) -> models.Event:
    db_event = models.Event(
        title=event.title,
        description=event.description,
        location=event.location,
        date=event.date,
        time=event.time,
        category=event.category,
        image_url=event.image_url,
        created_by_id=creator_id
    )
    db.add(db_event)
    db.commit()
    db.refresh(db_event)
    return db_event

def get_event(db: Session, event_id: int):
    return db.query(models.Event).filter(models.Event.id == event_id).first()

def list_events(db: Session, skip: int = 0, limit: int = 100):
    return db.query(models.Event).order_by(models.Event.date.desc().nullslast()).offset(skip).limit(limit).all()

# Favoritos
def add_favorite(db: Session, user_id: int, event_id: int):
    # Prevent duplicate
    exists = db.query(models.Favorite).filter(models.Favorite.user_id==user_id, models.Favorite.event_id==event_id).first()
    if exists:
        return exists
    fav = models.Favorite(user_id=user_id, event_id=event_id)
    db.add(fav)
    db.commit()
    db.refresh(fav)
    return fav

def remove_favorite(db: Session, user_id: int, event_id: int):
    fav = db.query(models.Favorite).filter(models.Favorite.user_id==user_id, models.Favorite.event_id==event_id).first()
    if fav:
        db.delete(fav)
        db.commit()
    return fav

def list_user_favorites(db: Session, user_id: int):
    return db.query(models.Event).join(models.Favorite, models.Favorite.event_id==models.Event.id).filter(models.Favorite.user_id==user_id).all()
