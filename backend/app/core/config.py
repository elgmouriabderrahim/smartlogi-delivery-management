from decimal import Decimal

from pydantic import SecretStr
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    APP_NAME: str = "SmartLogi"
    APP_VERSION: str = "1.0.0"
    DEBUG: bool = False
    LOG_LEVEL: str = "INFO"
    DATABASE_URL: str

    # Empty value = no authentication (local development only).
    API_KEY: SecretStr = SecretStr("")

    # LLM exposed through an OpenAI-compatible chat completions endpoint.
    LLM_API_URL: str = ""
    LLM_API_KEY: SecretStr = SecretStr("")
    LLM_MODEL: str = ""
    LLM_TIMEOUT: float = 30.0

    PRIX_BASE: Decimal = Decimal("20.00")
    PRIX_PAR_KG: Decimal = Decimal("5.00")

    model_config = SettingsConfigDict(env_file=".env", env_file_encoding="utf-8", extra="ignore")


settings = Settings()
