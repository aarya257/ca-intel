from pathlib import Path
from pydantic_settings import BaseSettings, SettingsConfigDict

# .env lives in the project root (ca-intel/), three levels above this file
ROOT_DIR = Path(__file__).resolve().parents[3]


class Settings(BaseSettings):
    database_url: str
    llm_provider: str = "ollama"
    ollama_model: str = "qwen2.5:3b"
    groq_api_key: str = ""
    gemini_api_key: str = ""

    model_config = SettingsConfigDict(env_file=ROOT_DIR / ".env", extra="ignore")


settings = Settings()
