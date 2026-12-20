# Auction Analyzer Bot

Бот для анализа вещей из Telegram-аукционов и сравнения цен с рынком Германии/Европы.

## Что делает

Пересылаешь боту пост с аукциона — бот разбирает его (название, размер,
состояние, стартовая цена, шаг ставки), сохраняет в SQLite и присылает
ссылки на поиск по Kleinanzeigen / Vinted / eBay.de.

Плюс Mini App «хакерский терминал» (`/webapp`) — страница со списком
сохранённых вещей (зелёный на чёрном, matrix, 0110).

## Запуск локально

```bash
pip install -r requirements.txt
cp .env.example .env        # и вставь BOT_TOKEN
python bot.py
```

Бот поднимает веб-сервер на `PORT` (по умолчанию 8080) и long-polling Telegram.

## Переменные окружения

| Переменная | Где взять / зачем |
|---|---|
| `BOT_TOKEN` | токен бота из @BotFather (обязательно) |
| `DATABASE_PATH` | путь к SQLite (по умолчанию `auction.db`) |
| `PORT` | порт веб-сервера (Railway задаёт сам) |
| `WEBAPP_URL` | публичный https-адрес Mini App (иначе берётся `RAILWAY_PUBLIC_DOMAIN`) |

## Файлы

- `bot.py` — Telegram-бот (aiogram), точка входа
- `parser.py` — разбор текста поста
- `market.py` — ссылки на поиск по рынку
- `server.py` — веб-сервер Mini App + API `/api/items`
- `webapp/index.html` — страница Mini App
- `db.py` — SQLite (SQLAlchemy)
- `models.py` — модель `AuctionItem`
- `config.py` — загрузка `.env` + `config.yaml`

## Деплой на Railway

1. Подключить этот GitHub-репозиторий в Railway (New Project → Deploy from GitHub).
2. Variables: добавить `BOT_TOKEN`.
3. Примонтировать Volume (например `/data`) и задать `DATABASE_PATH=/data/auction.db`,
   иначе SQLite стирается при каждом деплое.
