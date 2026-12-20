"""Загрузка конфигурации из .env и config.yaml."""
from __future__ import annotations

import os
from dataclasses import dataclass
from pathlib import Path

import yaml
from dotenv import load_dotenv

BASE_DIR = Path(__file__).resolve().parent


@dataclass
class Settings:
    bot_token: str
    parse_mode: str
    db_path: str
    currency: str
    port: int
    webapp_url: str | None


def load_settings() -> Settings:
    """Читает .env и config.yaml, возвращает настройки приложения."""
    load_dotenv(BASE_DIR / ".env")

    with open(BASE_DIR / "config.yaml", "r", encoding="utf-8") as f:
        cfg = yaml.safe_load(f) or {}

    token = os.getenv("BOT_TOKEN", "").strip()
    if not token:
        raise RuntimeError(
            "BOT_TOKEN не задан. Скопируй .env.example в .env и вставь токен бота."
        )

    # Порт веб-сервера: Railway передаёт $PORT
    port = int(os.getenv("PORT") or (cfg.get("webapp") or {}).get("port", 8080))

    # Публичный адрес Mini App: берём WEBAPP_URL или авто-домен Railway
    domain = os.getenv("RAILWAY_PUBLIC_DOMAIN", "").strip()
    webapp_url = os.getenv("WEBAPP_URL", "").strip() or (
        f"https://{domain}" if domain else None
    )

    return Settings(
        bot_token=token,
        parse_mode=(cfg.get("bot") or {}).get("parse_mode", "HTML"),
        db_path=os.getenv("DATABASE_PATH")
        or (cfg.get("database") or {}).get("path", "auction.db"),
        currency=(cfg.get("parsing") or {}).get("currency", "EUR"),
        port=port,
        webapp_url=webapp_url,
    )
