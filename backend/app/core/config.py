from pydantic_settings import BaseSettings
from functools import lru_cache

class Settings(BaseSettings):
    PROJECT_NAME: str = "Vendor Reliability Intelligence Platform"
    API_V1_STR: str = "/api/v1"
    
    SECRET_KEY: str = "33682915858cf85d7b5bdee5662bb1e51ba0e98031d22f7b447e1bc85d2dd76d"
    ALGORITHM: str = "HS256"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 60 * 24 * 8 
    
    # We will use SQLite for fast local deployment
    DATABASE_URL: str = "sqlite:///./backend_data.db"
    
    # Concurrency & Pool configuration
    DB_POOL_SIZE: int = 50
    DB_MAX_OVERFLOW: int = 100
    DB_POOL_TIMEOUT: int = 30

    # Gmail & SMTP Settings
    GMAIL_SMTP_HOST: str = "smtp.gmail.com"
    GMAIL_SMTP_PORT: int = 587
    GMAIL_SMTP_USER: str = ""
    GMAIL_SMTP_PASSWORD: str = ""
    GMAIL_FROM_EMAIL: str = "noreply@vendor-iq.com"
    GMAIL_FROM_NAME: str = "VendorIQ Platform"

    # Direct Google OAuth 2.0 Settings (from Google Cloud Console)
    GOOGLE_CLIENT_ID: str = ""
    
    # Coarena AI Model API Settings
    COARENA_BASE_URL: str = "https://coarena.ai/api/v1"
    COARENA_ANTHROPIC_BASE_URL: str = "https://coarena.ai/api"
    COARENA_API_KEY: str = "coa_f02c07c5"
    COARENA_DEFAULT_MODEL: str = "claude-haiku-5-5"
    
    class Config:
        case_sensitive = True

@lru_cache()
def get_settings():
    return Settings()
