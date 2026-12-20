from pathlib import Path
from pydantic_settings import BaseSettings, SettingsConfigDict

ROOT_DIR = Path(__file__).resolve().parents[3]


class Settings(BaseSettings):
    database_url: str
    llm_provider: str = "groq"          # groq | ollama | gemini
    llm_timeout: float = 60.0
    llm_fallbacks: str = "gemini,ollama"   # tried in order if the main provider fails
    llm_max_wait: float = 10.0             # longest we wait on a 429 before moving on
    groq_api_key: str = ""
    groq_model: str = "llama-3.3-70b-versatile"
    gemini_api_key: str = ""
    gemini_model: str = "gemini-2.5-flash"
    ollama_base_url: str = "http://localhost:11434"
    ollama_model: str = "qwen2.5:3b"

    model_config = SettingsConfigDict(env_file=ROOT_DIR / ".env", extra="ignore")


settings = Settings()