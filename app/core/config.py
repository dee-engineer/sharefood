import os
from dotenv import load_dotenv
load_dotenv()

class Settings:
    PROJECT_NAME: str = "Sharefood AI API"
    DATABASE_URL: str = os.getenv("DATABASE_URL", "sqlite:///./sharefood.db")
    UPLOAD_DIR: str = os.getenv("UPLOAD_DIR", "uploads")
    JWT_SECRET_KEY: str = os.getenv("JWT_SECRET_KEY", "supersecretkey")
    JWT_ALGORITHM: str = os.getenv("JWT_ALGORITHM", "HS256")

settings = Settings() 