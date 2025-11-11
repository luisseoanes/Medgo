# app/main.py
from fastapi import FastAPI, Depends, HTTPException, status
from fastapi.security import OAuth2PasswordBearer, OAuth2PasswordRequestForm
from sqlalchemy.orm import Session
from datetime import timedelta
from . import models, schemas, crud, auth, database
from .database import engine
from .deps import get_db
from fastapi.middleware.cors import CORSMiddleware
import os
from dotenv import load_dotenv
from jose import JWTError, jwt

load_dotenv()
ALGORITHM = os.getenv("ALGORITHM", "HS256")
SECRET_KEY = os.getenv("SECRET_KEY")
ACCESS_TOKEN_EXPIRE_MINUTES = int(os.getenv("ACCESS_TOKEN_EXPIRE_MINUTES", "120"))

models.Base.metadata.create_all(bind=engine)

app = FastAPI(title="MedGo API")

oauth2_scheme = OAuth2PasswordBearer(tokenUrl="/token")

# --- Permitir acceso desde tu frontend ---
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://127.0.0.1:5500"],  # Tu Live Server
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)



def get_current_user_from_token(token: str = Depends(oauth2_scheme), db: Session = Depends(get_db)):
    credentials_exception = HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED,
        detail="No se pudo validar las credenciales",
        headers={"WWW-Authenticate": "Bearer"},
    )
    try:
        payload = jwt.decode(token, SECRET_KEY, algorithms=[ALGORITHM])
        user_id: int = int(payload.get("user_id"))
        if user_id is None:
            raise credentials_exception
    except JWTError:
        raise credentials_exception
    user = db.query(models.User).filter(models.User.id == user_id).first()
    if user is None:
        raise credentials_exception
    return user


# ---- AUTH: signup & token ----
@app.post("/signup", response_model=schemas.UserOut)
def signup(user_in: schemas.UserCreate, db: Session = Depends(get_db)):
    existing = crud.get_user_by_email(db, user_in.email)
    if existing:
        raise HTTPException(status_code=400, detail="Usuario ya registrado")
    user = crud.create_user(db, user_in)
    return user

@app.post("/token", response_model=schemas.Token)
def login_for_access_token(form_data: OAuth2PasswordRequestForm = Depends(), db: Session = Depends(get_db)):
    user = crud.authenticate_user(db, form_data.username, form_data.password)
    if not user:
        raise HTTPException(status_code=401, detail="Usuario o contraseña incorrectos")
    access_token_expires = timedelta(minutes=ACCESS_TOKEN_EXPIRE_MINUTES)
    access_token = auth.create_access_token(data={"user_id": user.id}, expires_delta=access_token_expires)
    return {"access_token": access_token, "token_type": "bearer"}


# ---- EVENTS ----
@app.post("/events", response_model=schemas.EventOut, status_code=201)
def create_event(event_in: schemas.EventCreate, db: Session = Depends(get_db), current_user: models.User = Depends(get_current_user_from_token)):
    event = crud.create_event(db, event_in, creator_id=current_user.id)
    return event

@app.get("/events", response_model=list[schemas.EventOut])
def get_events(skip: int = 0, limit: int = 50, db: Session = Depends(get_db)):
    return crud.list_events(db, skip=skip, limit=limit)

@app.get("/events/{event_id}", response_model=schemas.EventOut)
def get_event_detail(event_id: int, db: Session = Depends(get_db)):
    event = crud.get_event(db, event_id)
    if not event:
        raise HTTPException(status_code=404, detail="Evento no encontrado")
    return event

# ---- FAVORITES ----
@app.post("/events/{event_id}/favorite", response_model=schemas.FavoriteOut)
def favorite_event(event_id: int, db: Session = Depends(get_db), current_user: models.User = Depends(get_current_user_from_token)):
    event = crud.get_event(db, event_id)
    if not event:
        raise HTTPException(status_code=404, detail="Evento no encontrado")
    fav = crud.add_favorite(db, current_user.id, event_id)
    return fav

@app.delete("/events/{event_id}/favorite", response_model=dict)
def unfavorite_event(event_id: int, db: Session = Depends(get_db), current_user: models.User = Depends(get_current_user_from_token)):
    fav = crud.remove_favorite(db, current_user.id, event_id)
    if not fav:
        raise HTTPException(status_code=404, detail="Favorito no encontrado")
    return {"detail": "Favorito eliminado"}

@app.get("/users/me/favorites", response_model=list[schemas.EventOut])
def get_my_favorites(db: Session = Depends(get_db), current_user: models.User = Depends(get_current_user_from_token)):
    events = crud.list_user_favorites(db, current_user.id)
    return events

@app.get("/users/me", response_model=schemas.UserOut)
def get_me(current_user: models.User = Depends(get_current_user_from_token)):
    return current_user
