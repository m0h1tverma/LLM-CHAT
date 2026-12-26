"""Application configuration loaded from environment variables (.env)."""

from __future__ import annotations

from functools import lru_cache

from pydantic import Field
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        extra="ignore",
    )

    llm_api_key: str = ""
    llm_base_url: str = "https://api.openai.com/v1"
    llm_model: str = "gpt-4o-mini"
    llm_temperature: float = Field(default=0.7, ge=0.0, le=2.0)
    llm_max_tokens: int = Field(default=2048, ge=64, le=16384)
    system_prompt: str = "You are a helpful, clear, and concise AI assistant."

    database_path: str = "./data/chat.db"
    host: str = "127.0.0.1"
    port: int = 8000

    @property
    def is_api_configured(self) -> bool:
        return bool(self.llm_api_key and self.llm_api_key != "your-api-key-here")


@lru_cache
def get_settings() -> Settings:
    return Settings()
