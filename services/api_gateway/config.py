from pydantic_settings import BaseSettings
import os

class Settings(BaseSettings):
    SECRET_KEY: str = os.getenv("SECRET_KEY", "your-super-secret-key-change-in-prod")
    ALGORITHM: str = "HS256"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 30
    DATABASE_URL: str = "postgresql://postgres:password@postgres:5432/ai_platform"
    REDIS_URL: str = "redis://redis:6379"
    
    class Config:
        env_file = "../../.env"

settings = Settings()
