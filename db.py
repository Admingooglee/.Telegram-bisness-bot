"""Работа с SQLite: подключение и сохранение вещей."""
from __future__ import annotations

from sqlalchemy import create_engine, select
from sqlalchemy.orm import sessionmaker

from models import AuctionItem, Base

_session_factory = None


def init_db(db_path: str) -> None:
    """Создаёт движок и таблицы (если их ещё нет)."""
    global _session_factory
    engine = create_engine(f"sqlite:///{db_path}", future=True)
    Base.metadata.create_all(engine)
    _session_factory = sessionmaker(bind=engine, expire_on_commit=False, future=True)


def save_item(item: AuctionItem) -> AuctionItem:
    """Сохраняет вещь в базу и возвращает её с присвоенным id."""
    if _session_factory is None:
        raise RuntimeError("DB не инициализирована: сначала вызови init_db()")
    with _session_factory() as session:
        session.add(item)
        session.commit()
        session.refresh(item)
        return item


def list_items(limit: int = 100) -> list[AuctionItem]:
    """Возвращает последние сохранённые вещи (новые сверху)."""
    if _session_factory is None:
        raise RuntimeError("DB не инициализирована: сначала вызови init_db()")
    with _session_factory() as session:
        stmt = select(AuctionItem).order_by(AuctionItem.id.desc()).limit(limit)
        return list(session.scalars(stmt))
