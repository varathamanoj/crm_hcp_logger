"""
Centralized application configuration.

All secrets/config are read from environment variables (see .env.example).
Never hardcode API keys or DB credentials.
"""
from functools import lru_cache
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", env_file_encoding="utf-8", extra="ignore")

    # --- LLM (Groq) ---
    groq_api_key: str = ""
    groq_model: str = "gemma2-9b-it"
    groq_context_model: str = "llama-3.3-70b-versatile"  # used for richer follow-up reasoning

    # --- Database ---
    # Defaults to a local SQLite file so the app runs out-of-the-box with
    # zero external setup. Swap DATABASE_URL for Postgres/MySQL in production
    # (see .env.example for both formats).
    database_url: str = "sqlite:///./crm_hcp.db"

    # --- App ---
    app_env: str = "development"
    cors_origins: str = "http://localhost:5173,http://localhost:3000"
    log_level: str = "INFO"

    @property
    def cors_origin_list(self) -> list[str]:
        return [origin.strip() for origin in self.cors_origins.split(",") if origin.strip()]


@lru_cache
def get_settings() -> Settings:
    return Settings()
