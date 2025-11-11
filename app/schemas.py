# app/schemas.py
from pydantic import BaseModel, EmailStr, Field
from typing import Optional
from datetime import date, time, datetime

# >>> Auth
class Token(BaseModel):
    access_token: str
    token_type: str

class TokenData(BaseModel):
    user_id: Optional[int] = None

class UserCreate(BaseModel):
    email: EmailStr
    password: str = Field(min_length=6)
    full_name: Optional[str] = None

class UserOut(BaseModel):
    id: int
    email: EmailStr
    full_name: Optional[str]
    created_at: datetime

    class Config:
        from_attributes = True

# >>> Events
class EventCreate(BaseModel):
    title: str
    description: Optional[str] = None
    location: Optional[str] = None
    date: Optional[date] = None
    time: Optional[time] = None
    category: Optional[str] = None
    image_url: Optional[str] = None

class EventOut(BaseModel):
    id: int
    title: str
    description: Optional[str]
    location: Optional[str]
    date: Optional[date]
    time: Optional[time]
    category: Optional[str]
    image_url: Optional[str]
    created_by_id: Optional[int]
    created_at: datetime

    class Config:
        from_attributes = True

# >>> Favorites
class FavoriteOut(BaseModel):
    id: int
    user_id: int
    event_id: int
    created_at: datetime

    class Config:
        from_attributes = True
