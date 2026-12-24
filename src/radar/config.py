from __future__ import annotations

from pathlib import Path

from pydantic import SecretStr, field_validator
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    """Application settings loaded from environment variables or .env file."""

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        extra="ignore",
    )

    # LLM provider (defaults to Groq; swap base_url/model for OpenRouter, OpenAI, or Ollama)
    llm_api_key: SecretStr
    llm_base_url: str = "https://api.groq.com/openai/v1"
    llm_model: str = "openai/gpt-oss-120b"
    request_delay_seconds: float = 12.0  # Paces Stage 1 calls under Groq's free 8k TPM ceiling

    # Gmail IMAP
    gmail_address: str
    gmail_app_password: SecretStr
    gmail_label: str = "TLDR"
    imap_host: str = "imap.gmail.com"

    # Pipeline controls
    max_emails_per_run: int = 10
    max_ideas_per_run: int = 2
    min_relevance_score: int = 7
    repo_root: Path = Path(".")
    state_file: Path = Path(".processed_uids.json")

    @field_validator("gmail_app_password")
    @classmethod
    def _strip_password_spaces(cls, value: SecretStr) -> SecretStr:
        cleaned = value.get_secret_value().replace(" ", "")
        return SecretStr(cleaned)