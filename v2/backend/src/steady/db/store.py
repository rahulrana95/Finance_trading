"""Screens, saved prices and annual results kept in the database. Same shape as the
in-memory store."""

from datetime import datetime

from sqlalchemy import Engine, select
from sqlalchemy.orm import Session

from steady.core.quality import Financials
from steady.db.codec import (
    closes_values,
    financials_values,
    screen_values,
    to_financials,
    to_prices,
    to_screen,
)
from steady.db.models import FundamentalsRecord, PriceHistory, ScreenRecord
from steady.domain import Screen, StoredPrices


class SqlStore:
    def __init__(self, engine: Engine) -> None:
        self._engine = engine

    def save_screen(self, screen: Screen) -> None:
        with Session(self._engine) as session, session.begin():
            session.add(ScreenRecord(**screen_values(screen)))

    def latest_screen(self) -> Screen | None:
        query = select(ScreenRecord).order_by(ScreenRecord.seq.desc()).limit(1)
        with Session(self._engine) as session:
            row = session.scalars(query).first()
            try:
                return to_screen(row) if row else None
            except (TypeError, KeyError):  # stored by an older version with other fields
                return None

    def stored_prices(self, symbol: str) -> StoredPrices | None:
        with Session(self._engine) as session:
            row = session.get(PriceHistory, symbol)
            return to_prices(row.closes, row.fetched_at) if row else None

    def save_prices(self, symbol: str, prices: StoredPrices) -> None:
        with Session(self._engine) as session, session.begin():
            session.merge(
                PriceHistory(
                    symbol=symbol, fetched_at=prices.fetched_at, closes=closes_values(prices)
                )
            )

    def stored_financials(self, symbol: str) -> tuple[Financials, datetime] | None:
        with Session(self._engine) as session:
            row = session.get(FundamentalsRecord, symbol)
            found = to_financials(row.body) if row else None
            return (found, row.fetched_at) if row and found else None

    def save_financials(self, symbol: str, financials: Financials, fetched_at: datetime) -> None:
        with Session(self._engine) as session, session.begin():
            session.merge(
                FundamentalsRecord(
                    symbol=symbol, fetched_at=fetched_at, body=financials_values(financials)
                )
            )

    def close(self) -> None:
        self._engine.dispose()
