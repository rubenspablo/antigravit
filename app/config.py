import os
from pydantic_settings import BaseSettings
from dotenv import load_dotenv

load_dotenv()

class Settings(BaseSettings):
    # Cloudflare D1
    CF_ACCOUNT_ID: str = os.getenv("CF_ACCOUNT_ID", "")
    CF_D1_DB_ID: str = os.getenv("CF_D1_DB_ID", "")
    CF_D1_TOKEN: str = os.getenv("CF_D1_TOKEN", "")

    # Redis
    REDIS_URL: str = os.getenv("REDIS_URL", "redis://localhost:6379/0")

    # Financeiro (FMP)
    FMP_API_KEY: str = os.getenv("FMP_API_KEY", "")

    # App Config
    APP_PORT: int = int(os.getenv("APP_PORT", 8000))
    APP_ENV: str = os.getenv("APP_ENV", "dev")
    APP_ADMIN_PASS: str = os.getenv("APP_ADMIN_PASS", "admin123")
    APP_ADMIN_MAIL: str = os.getenv("APP_ADMIN_MAIL", "admin@admin.com")
    
    SECRET_KEY: str = os.getenv("SECRET_KEY", "mudar_isso_em_producao")
    ALGORITHM: str = "HS256"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 30

settings = Settings()
