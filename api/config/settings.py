from functools import lru_cache

from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    """Configuration for the Open-Meteo API test suite.

    Values are read from environment variables (case-insensitive) or from a
    ``.env`` file placed in the project root.
    """

    model_config = SettingsConfigDict(env_file=".env", env_file_encoding="utf-8")

    BASE_URL: str = "https://api.open-meteo.com"
    TIMEOUT_SECONDS: int = 30
    RETRY_COUNT: int = 2


@lru_cache
def get_settings() -> Settings:
    return Settings()
