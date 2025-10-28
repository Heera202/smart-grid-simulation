import os
from pydantic_settings import BaseSettings

class Settings(BaseSettings):
    APP_NAME: str = "Smart Grid AI API"
    DEBUG: bool = bool(os.getenv("DEBUG", False))
    DATABASE_URL: str = os.getenv("DATABASE_URL", "sqlite:///./smartgrid.db")
    MODEL_PATH: str = os.getenv("MODEL_PATH", "./models")
    SECRET_KEY: str = os.getenv("SECRET_KEY", "your-secret-key-here")
    
    class Config:
        env_file = ".env"

settings = Settings()