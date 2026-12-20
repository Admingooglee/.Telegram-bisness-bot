"""Веб-сервер: раздаёт Telegram Mini App и API со списком сохранённых вещей."""
from __future__ import annotations

from pathlib import Path

from aiohttp import web

from db import list_items

WEBAPP_DIR = Path(__file__).resolve().parent / "webapp"


async def _index(request: web.Request) -> web.StreamResponse:
    """Отдаёт страницу Mini App."""
    return web.FileResponse(WEBAPP_DIR / "index.html")


async def _health(request: web.Request) -> web.StreamResponse:
    return web.json_response({"ok": True})


async def _api_items(request: web.Request) -> web.StreamResponse:
    """JSON со списком сохранённых вещей для страницы."""
    items = list_items(limit=100)
    payload = [
        {
            "id": it.id,
            "title": it.title,
            "size": it.size,
            "condition": it.condition,
            "start_price": float(it.start_price) if it.start_price is not None else None,
            "currency": it.currency,
            "bid_step": float(it.bid_step) if it.bid_step is not None else None,
            "source_chat": it.source_chat,
            "created_at": it.created_at.isoformat() if it.created_at else None,
        }
        for it in items
    ]
    return web.json_response({"items": payload})


def create_web_app() -> web.Application:
    app = web.Application()
    app.router.add_get("/", _index)
    app.router.add_get("/health", _health)
    app.router.add_get("/api/items", _api_items)
    return app


async def start_web_server(port: int) -> web.AppRunner:
    """Поднимает HTTP-сервер на 0.0.0.0:port и возвращает runner для остановки."""
    runner = web.AppRunner(create_web_app())
    await runner.setup()
    site = web.TCPSite(runner, host="0.0.0.0", port=port)
    await site.start()
    return runner
