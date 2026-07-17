"""Application configuration.

Loads settings from environment variables / a local .env file using
pydantic-settings. Centralizing configuration here keeps the rest of the
codebase free of `os.getenv` calls and gives us validated, typed settings.
"""

from __future__ import annotations

from functools import lru_cache
from pathlib import Path

from pydantic import Field, field_validator
from pydantic_settings import BaseSettings, SettingsConfigDict

BASE_DIR = Path(__file__).resolve().parent.parent.parent


class Settings(BaseSettings):
    """Typed, validated application settings.

    All values can be overridden via environment variables or a `.env`
    file placed at the project root (see `.env.example`).
    """

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        case_sensitive=False,
        extra="ignore",
    )

    # --- App metadata -----------------------------------------------------
    app_name: str = Field(default="Coding Agent")
    app_env: str = Field(default="development")
    debug: bool = Field(default=False)
    host: str = Field(default="127.0.0.1")
    port: int = Field(default=8000)

    # --- OpenAI -------------------------------------------------------------
    openai_api_key: str = Field(default="")
    openai_model: str = Field(default="gpt-4.1-mini")
    openai_reasoning_effort: str = Field(default="medium")
    openai_max_output_tokens: int = Field(default=4096)
    openai_request_timeout_seconds: float = Field(default=60.0)

    # --- Storage --------------------------------------------------------
    data_dir: Path = Field(default=BASE_DIR / "data")
    history_dir: Path = Field(default=BASE_DIR / "data" / "history")
    prompts_dir: Path = Field(default=BASE_DIR / "data" / "prompts")
    memory_dir: Path = Field(default=BASE_DIR / "data" / "memory")

    # --- Agent behavior ---------------------------------------------------
    max_memory_messages: int = Field(default=20)
    max_tool_call_iterations: int = Field(default=6)

    # --- CORS -----------------------------------------------------------
    cors_allow_origins: str = Field(default="*")

    # --- Logging ----------------------------------------------------------
    log_level: str = Field(default="INFO")

    @field_validator("openai_reasoning_effort")
    @classmethod
    def _validate_reasoning_effort(cls, value: str) -> str:
        allowed = {"minimal", "low", "medium", "high"}
        if value not in allowed:
            raise ValueError(f"openai_reasoning_effort must be one of {allowed}")
        return value

    @property
    def cors_origins_list(self) -> list[str]:
        if self.cors_allow_origins == "*":
            return ["*"]
        return [origin.strip() for origin in self.cors_allow_origins.split(",") if origin.strip()]

    def ensure_directories(self) -> None:
        """Create data directories on startup if they don't already exist."""
        for directory in (self.data_dir, self.history_dir, self.prompts_dir, self.memory_dir):
            directory.mkdir(parents=True, exist_ok=True)


@lru_cache
def get_settings() -> Settings:
    """Return a cached Settings instance (singleton per process)."""
    return Settings()
