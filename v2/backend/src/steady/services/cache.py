"""Saved prices and annual results, so a screen fetches only what is new.

Prices: once the day's market has closed and been fetched, the saved copy is used; otherwise
only the last few days are fetched and joined to the saved history. Results change a few times
a year, so the saved copy is used for a week.
"""

from datetime import date, timedelta

from steady.clock import Clock
from steady.constants import FUNDAMENTALS_MAX_AGE_DAYS, PRICE_REFETCH_OVERLAP_DAYS
from steady.core.calendar import last_market_close
from steady.core.quality import Financials
from steady.domain import Close, StoredPrices
from steady.ports import FundamentalsSource, PriceSource, Store


def join(saved: tuple[Close, ...], fresh: list[Close]) -> tuple[Close, ...]:
    """Saved closes before the first fresh day, then the fresh ones."""
    if not fresh:
        return saved
    first = fresh[0].day
    return tuple(c for c in saved if c.day < first) + tuple(fresh)


class CachedPrices:
    def __init__(self, source: PriceSource, store: Store, clock: Clock) -> None:
        self.name = source.name
        self.official = source.official
        self._source = source
        self._store = store
        self._clock = clock

    def daily_closes(self, symbol: str, since: date | None = None) -> list[Close]:
        """The full history; `since` is accepted for the PriceSource shape and not needed."""
        now = self._clock()
        saved = self._store.stored_prices(symbol)
        if saved and saved.closes and saved.fetched_at >= last_market_close(now):
            return list(saved.closes)
        if saved and saved.closes:
            start = saved.closes[-1].day - timedelta(days=PRICE_REFETCH_OVERLAP_DAYS)
            closes = join(saved.closes, self._source.daily_closes(symbol, start))
        else:
            closes = tuple(self._source.daily_closes(symbol))
        self._store.save_prices(symbol, StoredPrices(closes, now))
        return list(closes)


class CachedFundamentals:
    def __init__(self, source: FundamentalsSource, store: Store, clock: Clock) -> None:
        self._source = source
        self._store = store
        self._clock = clock

    def financials(self, symbol: str) -> Financials:
        now = self._clock()
        saved = self._store.stored_financials(symbol)
        if saved and saved[1] >= now - timedelta(days=FUNDAMENTALS_MAX_AGE_DAYS):
            return saved[0]
        fresh = self._source.financials(symbol)
        self._store.save_financials(symbol, fresh, now)
        return fresh
