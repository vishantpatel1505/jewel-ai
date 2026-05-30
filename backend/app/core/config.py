from __future__ import annotations

import os
from pathlib import Path
from typing import List

from dotenv import load_dotenv


dotenv_path = Path(__file__).resolve().parents[1].parent / ".env"
if dotenv_path.exists():
    load_dotenv(dotenv_path=dotenv_path)
else:
    load_dotenv()


def _to_int(value: str | None, default: int) -> int:
    try:
        return int(value) if value is not None else default
    except ValueError:
        return default


def _to_bool(value: str | None, default: bool) -> bool:
    if value is None:
        return default
    return str(value).strip().lower() in ("1", "true", "yes", "on")


def _split_origins(value: str | None) -> List[str]:
    if not value:
        return ["*"]
    return [origin.strip() for origin in value.split(",") if origin.strip()]


class Settings:
    app_name: str = os.getenv("APP_NAME", "JewelAI Studio")
    project_name: str = os.getenv("PROJECT_NAME", "JewelAI")
    debug: bool = _to_bool(os.getenv("DEBUG"), False)
    api_prefix: str = os.getenv("API_PREFIX", "/api")
    cors_origins: List[str] = _split_origins(os.getenv("CORS_ORIGINS"))
    default_sqlite = f"sqlite+aiosqlite:///{Path(__file__).resolve().parents[2] / 'jewelai.db'}"
    database_url: str = os.getenv("DATABASE_URL", default_sqlite)

    ai_provider: str = os.getenv("AI_PROVIDER", "ollama")
    image_provider: str = os.getenv("IMAGE_PROVIDER", "auto")
    ollama_base_url: str = os.getenv("OLLAMA_BASE_URL", "http://localhost:11434")
    ollama_model: str = os.getenv("OLLAMA_MODEL", "llama3.2")
    pollinations_base_url: str = os.getenv("POLLINATIONS_BASE_URL", "https://gen.pollinations.ai")
    pollinations_api_key: str | None = os.getenv("POLLINATIONS_API_KEY")

    port: int = _to_int(os.getenv("PORT"), 5050)


settings = Settings()
