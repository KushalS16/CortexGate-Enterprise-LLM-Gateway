from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    # =========================
    # DATABASE
    # =========================
    database_url: str = "sqlite:///./ai_platform.db"

    # =========================
    # SECURITY
    # =========================
    secret_key: str = "super-secret-key-change-in-production-2026"
    access_token_expire_minutes: int = 30

    # =========================
    # OPENAI
    # =========================
    openai_api_key: str = "sk-proj-dummy-key"

    # =========================
    # Pydantic v2 Config
    # =========================
    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        extra="ignore",        # 🔥 IMPORTANT — prevents env crash
        case_sensitive=False
    )


# Global settings instance
settings = Settings()