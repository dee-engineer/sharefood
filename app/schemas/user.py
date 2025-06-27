from pydantic import BaseModel, EmailStr, validator
from typing import Optional
import re
from datetime import datetime

class UserCreate(BaseModel):
    username: str
    email: EmailStr
    password: str

    @validator('password')
    def password_strength(cls, v):
        if len(v) < 8:
            raise ValueError('Password must be at least 8 characters long')
        if not re.search(r"[A-Z]", v):
            raise ValueError('Password must contain at least one uppercase letter')
        if not re.search(r"[a-z]", v):
            raise ValueError('Password must contain at least one lowercase letter')
        if not re.search(r"[0-9]", v):
            raise ValueError('Password must contain at least one digit')
        if not re.search(r"[!@#$%^&*(),.?\":{}|<>]", v):
            raise ValueError('Password must contain at least one special character')
        return v

class UserLogin(BaseModel):
    email: EmailStr
    password: str

class UserUpdate(BaseModel):
    username: Optional[str]
    bio: Optional[str]
    profile_picture: Optional[str]

class NotificationRead(BaseModel):
    id: int
    recipient_id: int
    actor_id: int
    type: str
    media_id: Optional[int] = None
    comment_id: Optional[int] = None
    read: int
    created_at: datetime

    class Config:
        orm_mode = True

class UserRead(BaseModel):
    id: int
    username: str
    email: str
    bio: Optional[str] = None
    profile_picture: Optional[str] = None

    class Config:
        orm_mode = True

class ChatRoomRead(BaseModel):
    id: int
    user1_id: int
    user2_id: int
    created_at: datetime
    class Config:
        orm_mode = True

class MessageRead(BaseModel):
    id: int
    room_id: int
    sender_id: int
    content: str
    created_at: datetime
    class Config:
        orm_mode = True 