from pydantic_settings import BaseSettings
from typing import List
import os

class Settings(BaseSettings):
    PROJECT_NAME: str = "Agrismart Africa"
    VERSION: str = "1.0.0"
    API_V1_STR: str = "/api/v1"
    
    # ✅ CORRECTION ICI
    DATABASE_URL: str = os.getenv(
        "DATABASE_URL",
        "postgresql://agrismart_user:changeme@postgres:5432/agrismart_db"
    )
    
    SECRET_KEY: str = os.getenv("SECRET_KEY", "your-secret-key-change-in-production")
    ALGORITHM: str = "HS256"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 30
    
    ALLOWED_ORIGINS: List[str] = [
        "http://localhost:3000",
        "http://localhost:80",
        "http://frontend:3000"
    ]
    
    class Config:
        case_sensitive = True
        env_file = ".env"  # ✅ Ajout de cette ligne

settings = Settings()