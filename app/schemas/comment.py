from pydantic import BaseModel
from typing import Optional
from datetime import datetime

class CommentCreate(BaseModel):
    content: str
    user_id: int
    parent_id: Optional[int] = None

class CommentRead(BaseModel):
    id: int
    media_id: int
    user_id: int
    content: str
    parent_id: Optional[int] = None
    created_at: datetime

    class Config:
        orm_mode = True 