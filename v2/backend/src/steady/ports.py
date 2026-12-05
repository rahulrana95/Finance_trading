"""Interfaces the services depend on; adapters implement them."""

from datetime import date, datetime
from threading import Lock
from typing import Protocol

from steady.core.quality import Financials
from steady.domain import Close, Idea, Run, Screen, StoredPrices


class PriceSourceError(Exception):
    """The price source could not give usable prices for a symbol."""


class PriceSource(Protocol):
    name: str
    official: bool

    def daily_closes(self, symbol: str, since: date | None = None) -> list[Close]:
        """Daily closes, oldest first, from `since` or the full history.

        Raises PriceSourceError.
        """
        ...


class FundamentalsError(Exception):
    """The source could not give annual results for a symbol."""


class FundamentalsSource(Protocol):
    def financials(self, symbol: str) -> Financials:
        """The last few years of annual results. Raises FundamentalsError."""
        ...


class Store(Protocol):
    """Where runs and ideas are kept."""

    lock: Lock

    def add_run(self, run: Run) -> None: ...
    def save_run(self, run: Run) -> None: ...
    def runs(self) -> list[Run]: ...
    def run(self, run_id: str) -> Run | None: ...
    def save_idea(self, idea: Idea) -> None: ...
    def ideas(self) -> list[Idea]: ...
    def open_idea(self, symbol: str) -> Idea | None: ...
    def expire(self, idea: Idea) -> None: ...
    def save_screen(self, screen: Screen) -> None: ...
    def latest_screen(self) -> Screen | None: ...
    def stored_prices(self, symbol: str) -> StoredPrices | None: ...
    def save_prices(self, symbol: str, prices: StoredPrices) -> None: ...
    def stored_financials(self, symbol: str) -> tuple[Financials, datetime] | None: ...
    def save_financials(
        self, symbol: str, financials: Financials, fetched_at: datetime
    ) -> None: ...
    def close(self) -> None: ...
