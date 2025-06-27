from pydantic import BaseModel
from typing import Optional
from datetime import datetime

class ReactionCreate(BaseModel):
    reaction_type: str
    user_id: int

class ReactionRead(BaseModel):
    id: int
    media_id: int
    user_id: int
    reaction_type: str
    created_at: datetime

    class Config:
        orm_mode = True 