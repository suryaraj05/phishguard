"""
Application Configuration
"""

import os
from pydantic_settings import BaseSettings
from typing import Optional


class Settings(BaseSettings):
    """Application settings"""
    
    # App settings
    APP_NAME: str = "Phishing Detection API"
    APP_VERSION: str = "1.0.0"
    DEBUG: bool = False
    
    # API settings
    API_PREFIX: str = "/api/v1"
    
    # JWT settings
    SECRET_KEY: str = os.getenv("SECRET_KEY", "your-super-secret-key-change-in-production")
    ALGORITHM: str = "HS256"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 60 * 24  # 24 hours
    
    # Firebase settings
    FIREBASE_API_KEY: str = "AIzaSyBnpL9yuXnNRD9ov2C4TDLlQhUkQNP8Jg8"
    FIREBASE_AUTH_DOMAIN: str = "phisingml-d6575.firebaseapp.com"
    FIREBASE_PROJECT_ID: str = "phisingml-d6575"
    FIREBASE_STORAGE_BUCKET: str = "phisingml-d6575.firebasestorage.app"
    FIREBASE_MESSAGING_SENDER_ID: str = "83477033354"
    FIREBASE_APP_ID: str = "1:83477033354:web:34b55f71350c4b1a825873"
    FIREBASE_CREDENTIALS_PATH: Optional[str] = os.getenv("FIREBASE_CREDENTIALS_PATH", os.path.join(os.path.dirname(__file__), '..', 'firebase-credentials.json'))
    
    # CORS settings
    CORS_ORIGINS: list = ["http://localhost:3000", "http://localhost:5173", "http://127.0.0.1:3000", "http://127.0.0.1:5173"]
    
    # Model settings
    MODEL_PATH: str = os.path.join(os.path.dirname(__file__), '..', 'models', 'phishing_model.joblib')
    
    class Config:
        env_file = ".env"
        case_sensitive = True


settings = Settings()
