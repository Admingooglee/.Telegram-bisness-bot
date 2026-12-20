"""Парсер текста поста с Telegram-аукциона.

Извлекает название, размер, состояние, стартовую цену и шаг ставки.
Чего нет в тексте — остаётся None. Ничего не додумываем.
"""
from __future__ import annotations

import re
from dataclasses import dataclass

# Токен валюты -> код
_CURRENCY_MAP = {
    "грн": "UAH", "₴": "UAH", "uah": "UAH", "гривень": "UAH", "гривен": "UAH",
    "руб": "RUB", "₽": "RUB", "rub": "RUB",
    "€": "EUR", "eur": "EUR", "евро": "EUR", "євро": "EUR",
    "$": "USD", "usd": "USD", "дол": "USD",
    "zł": "PLN", "pln": "PLN",
}

# Ключевые слова полей (укр/рус/англ)
_FIELD_KEYWORDS = {
    "size": r"(?:розмір|размер|размерчик|р-р|size)",
    "condition": r"(?:стан|состояние|condition)",
    "start_price": r"(?:старт[\w\s]{0,12}цена|старт|начальна\s+цена|начальная\s+цена|start)",
    "bid_step": r"(?:крок|шаг|step)",
}
_ALL_KEYWORDS = "(?:" + "|".join(_FIELD_KEYWORDS.values()) + ")"

# Эмодзи и служебные символы, которые нужно убрать из названия
_EMOJI_RE = re.compile(
    "[\U0001F000-\U0001FAFF\u2600-\u27BF\u2B00-\u2BFF\u2190-\u21FF\uFE0F\u200d]"
)


@dataclass
class ParsedItem:
    title: str
    size: str | None
    condition: str | None
    start_price: float | None
    currency: str | None
    bid_step: float | None
    raw_text: str


def _clean_title(text: str) -> str:
    """Берёт первую строку, убирает эмодзи и мусор по краям."""
    stripped = text.strip()
    if not stripped:
        return ""
    line = stripped.splitlines()[0]
    line = _EMOJI_RE.sub(" ", line)
    line = re.sub(r"^[\s\W_]+", "", line)
    line = re.sub(r"[\s\W_]+$", "", line)
    return re.sub(r"\s+", " ", line).strip()


def _parse_number(value: str | None) -> float | None:
    """Достаёт число из строки вида '200 грн' / '1 500' / '9,5'."""
    if not value:
        return None
    match = re.search(r"\d[\d\s.,]*", value)
    if not match:
        return None
    raw = match.group(0).replace(" ", "").replace("\u00a0", "")
    if "," in raw and "." in raw:
        raw = raw.replace(",", "").rstrip(".")
    elif "," in raw:
        raw = raw.replace(",", ".")
    try:
        return float(raw)
    except ValueError:
        return None


def _detect_currency(value: str | None) -> str | None:
    if not value:
        return None
    low = value.lower()
    for token, code in _CURRENCY_MAP.items():
        if token in low:
            return code
    return None


def _field(text: str, key: str) -> str | None:
    """Значение поля: текст после ключевого слова до следующего ключевого слова/конца строки."""
    pattern = rf"{_FIELD_KEYWORDS[key]}\s*[:\-]?\s*(.+?)(?=\s*{_ALL_KEYWORDS}\b|\n|$)"
    match = re.search(pattern, text, re.IGNORECASE)
    return match.group(1).strip() if match else None


def parse_post(text: str) -> ParsedItem:
    """Главная функция: превращает текст поста в структуру."""
    text = (text or "").strip()

    size_value = _field(text, "size")
    condition_value = _field(text, "condition")
    price_value = _field(text, "start_price")
    step_value = _field(text, "bid_step")

    first_keyword = re.search(_ALL_KEYWORDS, text, re.IGNORECASE)
    title_source = text[: first_keyword.start()] if first_keyword else text
    title = _clean_title(title_source) or _clean_title(text) or "Без названия"

    return ParsedItem(
        title=title,
        size=size_value,
        condition=condition_value,
        start_price=_parse_number(price_value),
        currency=_detect_currency(price_value) or _detect_currency(text),
        bid_step=_parse_number(step_value),
        raw_text=text,
    )
