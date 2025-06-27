from fastapi import FastAPI
from app.core.config import settings
from app.api.v1.routes import user, auth, media, chat
import logging

logging.basicConfig(level=logging.INFO)

app = FastAPI(title=settings.PROJECT_NAME)

app.include_router(user.router, prefix="/api/v1/user", tags=["User"])
app.include_router(auth.router, prefix="/api/v1/auth", tags=["Auth"])
app.include_router(media.router, prefix="/api/v1/media", tags=["Media"])
app.include_router(chat.router, prefix="/api/v1/chat", tags=["Chat"]) 