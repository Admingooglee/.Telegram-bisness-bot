# Auction Analyzer Bot

Бот для анализа вещей из Telegram-аукционов и сравнения цен с рынком Германии/Европы.

## Что делает (Milestone 1)

Пересылаешь боту пост с аукциона — бот разбирает его (название, размер,
состояние, стартовая цена, шаг ставки), сохраняет в SQLite и присылает
ссылки на поиск по Kleinanzeigen / Vinted / eBay.de.

## Запуск

```bash
pip install -r requirements.txt
cp .env.example .env        # и вставь BOT_TOKEN
python bot.py
```

## Файлы

- `bot.py` — Telegram-бот (aiogram), точка входа
- `parser.py` — разбор текста поста
- `market.py` — ссылки на поиск по рынку
- `db.py` — SQLite (SQLAlchemy)
- `models.py` — модель `AuctionItem`
- `config.py` — загрузка `.env` + `config.yaml`
