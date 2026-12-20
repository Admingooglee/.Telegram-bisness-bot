"""Ссылки на поиск вещи по рынку Германии/Европы.

Сейчас это прямые ссылки на поиск (без API и без скрапа).
В Milestone 2 eBay заменим на числа через официальный Browse API.
"""
from __future__ import annotations

from urllib.parse import quote_plus

# Название источника -> шаблон поиска ({q} — url-encoded запрос)
_SEARCH_URLS = {
    "Kleinanzeigen": "https://www.kleinanzeigen.de/s-suchanfrage.html?keywords={q}",
    "Vinted": "https://www.vinted.de/catalog?search_text={q}",
    "eBay.de": "https://www.ebay.de/sch/i.html?_nkw={q}",
}


def build_query(title: str, max_words: int = 6) -> str:
    """Короткий запрос из названия: первые несколько слов (полный заголовок слишком узкий)."""
    words = (title or "").split()
    return " ".join(words[:max_words])


def build_search_links(title: str) -> dict[str, str]:
    """Возвращает словарь {имя площадки: ссылка на поиск}."""
    query = quote_plus(build_query(title))
    return {name: tpl.format(q=query) for name, tpl in _SEARCH_URLS.items()}
