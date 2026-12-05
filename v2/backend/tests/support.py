"""Fakes and builders shared by tests."""

from datetime import date, timedelta

from steady.core.quality import Financials
from steady.domain import Close
from steady.ports import FundamentalsError, PriceSourceError


def closes(prices: list[float], end: date = date(2026, 11, 17)) -> list[Close]:
    """Consecutive calendar days ending on `end`."""
    start = end - timedelta(days=len(prices) - 1)
    return [Close(start + timedelta(days=i), p) for i, p in enumerate(prices)]


class FakePrices:
    """A price source with fixed answers. A symbol mapped to None fails."""

    def __init__(
        self,
        data: dict[str, list[Close] | None] | None = None,
        default: list[Close] | None = None,
        official: bool = False,
    ) -> None:
        self.name = "Fake prices"
        self.official = official
        self.calls: list[str] = []
        self.since: list[date | None] = []
        self._data = data or {}
        self._default = default

    def daily_closes(self, symbol: str, since: date | None = None) -> list[Close]:
        self.calls.append(symbol)
        self.since.append(since)
        answer = self._data.get(symbol, self._default)
        if answer is None:
            raise PriceSourceError(f"no prices for {symbol}")
        return [c for c in answer if since is None or c.day >= since]


class FakeFundamentals:
    """Fixed annual results. A symbol mapped to None fails; unknown symbols get `default`."""

    def __init__(
        self, data: dict[str, Financials | None] | None = None, default: Financials | None = None
    ) -> None:
        self.calls: list[str] = []
        self._data = data or {}
        self._default = default

    def financials(self, symbol: str) -> Financials:
        self.calls.append(symbol)
        answer = self._data.get(symbol, self._default)
        if answer is None:
            raise FundamentalsError(f"no results for {symbol}")
        return answer


def results(
    revenue: tuple[float | None, ...] = (100.0, 110.0, 125.0, 140.0),
    profit: tuple[float | None, ...] = (10.0, 11.0, 13.0, 15.0),
    cash_flow: tuple[float | None, ...] = (8.0, 9.0, 10.0, 12.0),
    debt: float | None = 20.0,
    equity: float | None = 100.0,
) -> Financials:
    """Four years of steady growth unless told otherwise."""
    years = tuple(str(2023 + i) for i in range(len(revenue)))
    return Financials(years, revenue, profit, cash_flow, debt, equity)
