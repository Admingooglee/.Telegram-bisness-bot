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

    return Settings(
        bot_token=token,
        parse_mode=(cfg.get("bot") or {}).get("parse_mode", "HTML"),
        db_path=os.getenv("DATABASE_PATH")
        or (cfg.get("database") or {}).get("path", "auction.db"),
        currency=(cfg.get("parsing") or {}).get("currency", "EUR"),
    )
