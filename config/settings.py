from functools import lru_cache

from pydantic import Field
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    """Runtime settings loaded from environment variables or a local .env file."""

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        extra="ignore",
    )

    app_name: str = "TradeDataAgent"
    app_env: str = "local"
    log_level: str = "INFO"

    database_url: str = "postgresql+psycopg://tradedata:tradedata@localhost:5432/tradedata"
    redis_url: str = "redis://localhost:6379/0"
    milvus_uri: str = "http://localhost:19530"
    kafka_bootstrap_servers: str = "localhost:9092"

    openai_api_key: str = ""
    openai_base_url: str = ""
    default_model: str = "gpt-4.1-mini"
    embedding_model: str = "text-embedding-3-small"

    llm_timeout_seconds: int = 60
    llm_max_retries: int = 2
    agent_max_steps: int = 12
    agent_task_stream: str = "agent:tasks"
    agent_result_stream: str = "agent:results"
    agent_event_stream: str = "agent:events"

    @property
    def has_llm_key(self) -> bool:
        return bool(self.openai_api_key.strip())

    def require_llm_key(self) -> None:
        if not self.has_llm_key:
            raise RuntimeError(
                "OPENAI_API_KEY is not configured. Copy .env.example to .env and set OPENAI_API_KEY."
            )


@lru_cache
def get_settings() -> Settings:
    return Settings()
