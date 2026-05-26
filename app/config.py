from functools import lru_cache

from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    service_name: str = "asr-tts-gateway"
    default_language: str = "vi"
    retry_attempts: int = 2
    provider_timeout_seconds: float = 10.0
    stream_idle_timeout_seconds: float = 60.0

    model_config = SettingsConfigDict(env_prefix="GATEWAY_", env_file=".env")


@lru_cache
def get_settings() -> Settings:
    return Settings()
