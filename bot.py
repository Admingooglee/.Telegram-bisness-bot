"""Auction Analyzer Bot — Milestone 1.

Принимает пересланный пост с аукциона, разбирает его, сохраняет в SQLite
и отвечает распознанными полями + ссылками на поиск по рынку.
"""
from __future__ import annotations

import asyncio
import logging

from aiogram import Bot, Dispatcher, F
from aiogram.filters import CommandStart
from aiogram.types import Message

from config import load_settings
from db import init_db, save_item
from market import build_search_links
from models import AuctionItem
from parser import ParsedItem, parse_post

logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(message)s")
logger = logging.getLogger("auction-bot")

settings = load_settings()
dp = Dispatcher()


def _source_title(message: Message) -> str | None:
    """Название канала-источника, если пост переслан."""
    origin = getattr(message, "forward_origin", None)
    chat = getattr(origin, "chat", None) if origin is not None else None
    if chat is not None:
        return getattr(chat, "title", None) or getattr(chat, "full_name", None)
    return message.chat.title or message.chat.username or str(message.chat.id)


def _format_reply(parsed: ParsedItem) -> str:
    unit = parsed.currency or ""
    price = "—" if parsed.start_price is None else f"{parsed.start_price:g} {unit}".strip()
    step = "—" if parsed.bid_step is None else f"{parsed.bid_step:g} {unit}".strip()

    lines = [
        "<b>Разобрал пост:</b>",
        f"Название: {parsed.title}",
        f"Размер: {parsed.size or '—'}",
        f"Состояние: {parsed.condition or '—'}",
        f"Старт: {price}",
        f"Шаг: {step}",
        "",
        "<b>Посмотреть рынок:</b>",
    ]
    for name, url in build_search_links(parsed.title).items():
        lines.append(f'• <a href="{url}">{name}</a>')
    return "\n".join(lines)


@dp.message(CommandStart())
async def cmd_start(message: Message) -> None:
    await message.answer(
        "Привет! Перешли мне пост с Telegram-аукциона — "
        "разберу его и дам ссылки на поиск по рынку."
    )


@dp.message(F.text)
async def on_text(message: Message) -> None:
    parsed = parse_post(message.text or "")
    item = AuctionItem(
        title=parsed.title,
        size=parsed.size,
        condition=parsed.condition,
        start_price=parsed.start_price,
        currency=parsed.currency,
        bid_step=parsed.bid_step,
        source_chat=_source_title(message),
        source_message_id=message.message_id,
        raw_text=parsed.raw_text,
    )
    save_item(item)
    logger.info("Saved item id=%s title=%r", item.id, item.title)
    await message.answer(_format_reply(parsed), disable_web_page_preview=True)


async def main() -> None:
    init_db(settings.db_path)
    bot = Bot(token=settings.bot_token, parse_mode=settings.parse_mode)
    logger.info("Bot started. DB=%s", settings.db_path)
    await dp.start_polling(bot)


if __name__ == "__main__":
    asyncio.run(main())
