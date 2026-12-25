from functools import lru_cache
from pathlib import Path
from typing import Self

from pydantic import Field, model_validator
from pydantic_settings import BaseSettings, SettingsConfigDict

BACKEND_DIR = Path(__file__).resolve().parent.parent


class Settings(BaseSettings):
    """Application settings, read from environment variables and backend/.env."""

    model_config = SettingsConfigDict(
        env_file=BACKEND_DIR / ".env",
        extra="ignore",
        hide_input_in_errors=True,  # keep secrets out of startup errors
    )

    database_url: str
    test_database_url: str | None = None
    jwt_secret: str = Field(min_length=32)  # the minimum for HS256
    jwt_algorithm: str = "HS256"
    jwt_expire_minutes: int = 10080  # 7 days
    frontend_origin: str = "http://localhost:5173"
    # Emails about shared links; without a URL none are sent.
    n8n_share_webhook_url: str = ""
    n8n_webhook_secret: str = ""
    # The AI models for questions: any OpenAI-style API, by default the local Ollama.
    ai_base_url: str = "http://localhost:11434/v1"
    ai_api_key: str = ""
    ai_embed_model: str = "nomic-embed-text:latest"
    ai_chat_model: str = "llama3.2:latest"
    # Hostname the MCP server is reached at once deployed; empty accepts only localhost.
    mcp_public_host: str = ""

    @model_validator(mode="after")
    def webhook_needs_a_secret(self) -> Self:
        if self.n8n_share_webhook_url and not self.n8n_webhook_secret:
            raise ValueError("N8N_WEBHOOK_SECRET is required when N8N_SHARE_WEBHOOK_URL is set")
        return self


@lru_cache
def get_settings() -> Settings:
    return Settings()
