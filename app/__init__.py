from pathlib import Path
from pydantic import BaseSettings


class Settings(BaseSettings):
    """
    Application configuration/settings.
    Values can be overridden via environment variables.
    """

    groq_api_key: str | None = None

    # Single SQLite database file for now
    db_file: str = str(Path(__file__).parent / "current.db")

    # LLM model name used with Groq
    llm_model_name: str = "llama-3-8b-8192"

    class Config:
        env_prefix = ""
        case_sensitive = False


settings = Settings()
