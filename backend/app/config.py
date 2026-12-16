from pathlib import Path
from pydantic_settings import BaseSettings, SettingsConfigDict

# Point to backend/.env regardless of which folder we run commands from
ENV_PATH = Path(__file__).resolve().parent.parent / ".env"


class Settings(BaseSettings):
    DATABASE_URL: str
    SECRET_KEY: str
    JWT_ALGORITHM: str = "HS256"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 60

    model_config = SettingsConfigDict(env_file=ENV_PATH, extra="ignore")


settings = Settings()
