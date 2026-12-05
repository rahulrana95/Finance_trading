"""In-memory store, used when no database is set. Lost on restart."""

from datetime import datetime

from steady.core.quality import Financials
from steady.domain import IndexList, Logo, Screen, StoredPrices


class MemoryStore:
    def __init__(self) -> None:
        self._screen: Screen | None = None
        self._prices: dict[str, StoredPrices] = {}
        self._financials: dict[str, tuple[Financials, datetime]] = {}
        self._indices: dict[str, IndexList] = {}
        self._logos: dict[str, Logo] = {}

    def save_screen(self, screen: Screen) -> None:
        self._screen = screen

    def latest_screen(self) -> Screen | None:
        return self._screen

    def stored_prices(self, symbol: str) -> StoredPrices | None:
        return self._prices.get(symbol)

    def save_prices(self, symbol: str, prices: StoredPrices) -> None:
        self._prices[symbol] = prices

    def stored_financials(self, symbol: str) -> tuple[Financials, datetime] | None:
        return self._financials.get(symbol)

    def save_financials(self, symbol: str, financials: Financials, fetched_at: datetime) -> None:
        self._financials[symbol] = (financials, fetched_at)

    def stored_indices(self) -> list[IndexList]:
        return list(self._indices.values())

    def save_index(self, index: IndexList) -> None:
        self._indices[index.name] = index

    def stored_logo(self, symbol: str) -> Logo | None:
        return self._logos.get(symbol)

    def save_logo(self, symbol: str, logo: Logo) -> None:
        self._logos[symbol] = logo

    def close(self) -> None:
        """Nothing to release."""
