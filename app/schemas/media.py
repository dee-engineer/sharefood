from pydantic import BaseModel
from typing import Optional
from datetime import datetime

class MediaCreate(BaseModel):
    file_path: str
    media_type: str  # 'image' or 'video'
    description: Optional[str] = None
    hashtags: Optional[str] = None
    location: Optional[str] = None

class MediaRead(BaseModel):
    id: int
    user_id: int
    file_path: str
    media_type: str
    description: Optional[str] = None
    hashtags: Optional[str] = None
    location: Optional[str] = None
    created_at: datetime

    class Config:
        orm_mode = True

class ViewCreate(BaseModel):
    user_id: int

class ViewCount(BaseModel):
    media_id: int
    count: int

class ShareCreate(BaseModel):
    user_id: int

class ShareCount(BaseModel):
    media_id: int
    count: int

class FavoriteCreate(BaseModel):
    user_id: int
    media_id: int

class FavoriteRead(BaseModel):
    id: int
    user_id: int
    media_id: int
    created_at: datetime

    class Config:
        orm_mode = True 