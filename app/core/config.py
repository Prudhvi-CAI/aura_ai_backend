import os
from functools import lru_cache
from pathlib import Path

from dotenv import load_dotenv
from pydantic import Field
from pydantic_settings import BaseSettings

load_dotenv(Path(__file__).resolve().parents[2] / ".env")


class Settings(BaseSettings):
    app_name: str = Field(default="ComplaintAI API")
    app_version: str = Field(default="1.0.0")
    debug: bool = Field(default=False)
    host: str = Field(default="0.0.0.0")
    port: int = Field(default=8000)

    mongo_uri: str = Field(default="mongodb://localhost:27017")
    mongo_db_name: str = Field(default="complaint_ai")

    gemini_api_key: str = Field(default="")
    gemini_model: str = Field(default="gemini-2.0-flash")

    cors_origins: str = Field(default="http://localhost:3000,http://localhost:5173,https://aura-ai-22.vercel.app")

    upload_dir: str = Field(default="uploads")
    max_upload_size_mb: int = Field(default=10)

    class Config:
        env_file = None


@lru_cache(maxsize=1)
def get_settings() -> Settings:
    return Settings()
