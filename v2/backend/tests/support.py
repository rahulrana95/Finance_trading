"""Fakes and builders shared by tests."""

from collections.abc import Callable
from datetime import UTC, date, datetime, timedelta
from typing import Any

from steady.core.quality import Financials
from steady.domain import Candle, Close, IndexMember, OptionDay
from steady.ports import (
    CandleError,
    FundamentalsError,
    IndexSourceError,
    LogoSourceError,
    OptionDataError,
    PriceSourceError,
    QuoteError,
)
from steady.signals.model import Quote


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


class FakeIndices:
    """Fixed index members by file key. A key mapped to None fails; others get a single member."""

    def __init__(self, data: dict[str, list[IndexMember] | None] | None = None) -> None:
        self.calls: list[str] = []
        self._data = data or {}

    def members(self, key: str) -> list[IndexMember]:
        self.calls.append(key)
        answer = self._data.get(
            key, [IndexMember("TITAN", "Titan Company Ltd.", "Consumer Durables", "INE280A01028")]
        )
        if answer is None:
            raise IndexSourceError(f"no list for {key}")
        return answer


PNG = b"\x89PNG fake icon"


class FakeLogos:
    """Websites by symbol (None: no website; "down": the source fails); icons for every site
    except those containing "noicon"."""

    def __init__(self, sites: dict[str, str | None] | None = None) -> None:
        self.calls: list[str] = []
        self._sites = sites or {}

    def website(self, symbol: str) -> str | None:
        self.calls.append(symbol)
        site = self._sites.get(symbol, f"https://www.{symbol.lower()}.com")
        if site == "down":
            raise LogoSourceError("profile source is down")
        return site

    def icon(self, website: str) -> tuple[bytes, str] | None:
        if "iconfail" in website:
            raise LogoSourceError("icon source is down")
        return None if "noicon" in website else (PNG, "image/png")


class FakeOptionDays:
    """Option days by date: a list of bars, "holiday", or "down" (the source fails).
    Days not listed are holidays."""

    def __init__(
        self, data: dict[date, Any] | None = None, clock: Callable[[], datetime] | None = None
    ) -> None:
        self.calls: list[date] = []
        self._data = data or {}
        self._clock = clock or (lambda: datetime(2026, 12, 7, tzinfo=UTC))

    def option_day(self, day: date) -> OptionDay:
        self.calls.append(day)
        found = self._data.get(day, "holiday")
        if found == "down":
            raise OptionDataError(f"No NSE F&O file for {day}: down")
        if found == "holiday":
            return OptionDay(day, (), True, self._clock())
        return OptionDay(day, tuple(found), False, self._clock())


class FakeCandles:
    """Bars by (symbol, interval); a symbol mapped to None fails."""

    name = "Fake candles"
    live = False

    def __init__(self, data: dict[str, list[Candle] | None] | None = None) -> None:
        self.calls: list[tuple[str, str]] = []
        self._data = data or {}

    def candles(self, symbol: str, interval: str) -> list[Candle]:
        self.calls.append((symbol, interval))
        found = self._data.get(
            symbol, [Candle(datetime(2026, 12, 4, tzinfo=UTC), 1, 2, 0.5, 1.5, 10)]
        )
        if found is None:
            raise CandleError(f"Could not fetch chart prices for {symbol}")
        return found


def trend_bars(
    n: int = 300, up: float = 1.2, down: float = 0.5, end: datetime | None = None
) -> list[Candle]:
    """Daily bars rising `up` then falling `down` in turn, ending the day before `end`."""
    last = end or datetime(2026, 11, 16, tzinfo=UTC)
    out, close = [], 100.0
    for i in range(n):
        close += up if i % 2 == 0 else -down
        at = last - timedelta(days=n - 1 - i)
        out.append(Candle(at, close, close + 0.5, close - 0.5, close, 1000))
    return out


class FakeQuotes:
    """Live prices from a dict; `error` makes the next call fail; `age` makes them old."""

    name = "Fake quotes"

    def __init__(self, clock: Callable[[], datetime], prices: dict[str, float]) -> None:
        self.clock, self.prices = clock, prices
        self.error: str | None = None
        self.age = timedelta(0)

    def quotes(self, symbols: list[str]) -> dict[str, Quote]:
        if self.error:
            raise QuoteError(self.error)
        at = self.clock() - self.age
        return {s: Quote(s, p, at) for s, p in self.prices.items()}
