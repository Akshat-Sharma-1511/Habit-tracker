from pathlib import Path
from pydantic_settings import BaseSettings, SettingsConfigDict

# Point to backend/.env regardless of which folder we run commands from
ENV_PATH = Path(__file__).resolve().parent.parent / ".env"


class Settings(BaseSettings):
    DATABASE_URL: str

    model_config = SettingsConfigDict(env_file=ENV_PATH, extra="ignore")


settings = Settings()
