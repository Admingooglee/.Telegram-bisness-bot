"""Модели данных Auction Analyzer Bot (SQLAlchemy 2.0)."""
from __future__ import annotations

from datetime import datetime, timezone

from sqlalchemy import DateTime, Integer, Numeric, String, Text
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column


class Base(DeclarativeBase):
    """Базовый класс для всех моделей."""


class AuctionItem(Base):
    """Вещь с Telegram-аукциона, полученная из пересланного поста."""

    __tablename__ = "auction_items"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)

    # Данные, извлечённые из поста
    title: Mapped[str] = mapped_column(String(255))  # название
    size: Mapped[str | None] = mapped_column(String(64))  # размер
    condition: Mapped[str | None] = mapped_column(String(128))  # состояние
    start_price: Mapped[float | None] = mapped_column(Numeric(10, 2))  # стартовая цена
    currency: Mapped[str | None] = mapped_column(String(8), default="EUR")
    bid_step: Mapped[float | None] = mapped_column(Numeric(10, 2))  # шаг ставки

    # Источник поста
    source_chat: Mapped[str | None] = mapped_column(String(255))
    source_message_id: Mapped[int | None] = mapped_column(Integer)
    raw_text: Mapped[str | None] = mapped_column(Text)

    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        default=lambda: datetime.now(timezone.utc),
    )

    def __repr__(self) -> str:
        return (
            f"<AuctionItem id={self.id} title={self.title!r} "
            f"price={self.start_price}>"
        )
