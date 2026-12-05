"""Plain data shapes shared by adapters and services."""

from dataclasses import dataclass
from datetime import date, datetime
from typing import Any

from fintrade.core.bars import DailyContractBar

from steady.core.quality import Quality
from steady.core.screen import Odds, Recovery
from steady.core.why import FallWhy


@dataclass(frozen=True)
class Close:
    day: date
    close: float
    volume: float = 0.0  # shares traded that day


@dataclass(frozen=True)
class Listing:
    symbol: str
    name: str
    industry: str


@dataclass(frozen=True)
class Evidence:
    """One thing the confidence rests on, and whether it holds today."""

    label: str
    met: bool
    detail: str


@dataclass(frozen=True)
class ScreenRow:
    """One stock that is in a deep fall today."""

    symbol: str
    name: str
    industry: str
    last_price: float
    price_as_of: str
    year_high: float
    below_pct: float
    level: float
    own_falls: int
    own_higher_after_year: int
    own_falls_with_year: int
    own_recovery: tuple[Recovery, ...]  # this stock's own falls of the same depth
    worst_day_pct: float  # biggest one-day drop in the last year; a huge one suggests a demerger
    quality: Quality
    confidence: str
    evidence: tuple[Evidence, ...]
    market_cap: float | None  # rupees: shares outstanding x last price
    size: str  # large, mid or small, by market-cap rank in the list; "" when unknown
    traded_value: float  # average rupees traded a day over the last month
    volume: float  # average shares traded a day over the last month
    why: FallWhy


@dataclass(frozen=True)
class Signal:
    """A past moment a stock fell 25%+ while the whole market was in a deep fall, and what came
    next. `steady` is judged on today's results, so it flatters old signals (see the research)."""

    symbol: str
    name: str
    day: str
    price: float
    below_pct: float
    market_below_pct: float
    steady: bool
    best: tuple[float | None, ...]  # largest rise within 1, 3, 6 and 12 months
    end_12m: float | None
    worst_12m: float | None


@dataclass(frozen=True)
class MarketPoint:
    day: str
    close: float
    below_pct: float


@dataclass(frozen=True)
class Screen:
    id: str
    created_at: datetime
    universe: int
    priced: int
    market_below_pct: float
    market: str
    odds: tuple[Odds, ...]
    rows: tuple[ScreenRow, ...]
    signals: tuple[Signal, ...]
    market_series: tuple[MarketPoint, ...]


@dataclass(frozen=True)
class StoredPrices:
    closes: tuple[Close, ...]
    fetched_at: datetime


@dataclass(frozen=True)
class IndexMember:
    symbol: str
    company: str
    industry: str
    isin: str
    lot: int | None = None  # F&O lot size; only on the F&O list


@dataclass(frozen=True)
class IndexList:
    """One NSE index and its members, as published on `fetched_at`."""

    name: str
    group: str
    members: tuple[IndexMember, ...]
    fetched_at: datetime


@dataclass(frozen=True)
class Logo:
    """A company's website and its small icon; both None when not found."""

    website: str | None
    image: bytes | None
    content_type: str
    fetched_at: datetime


@dataclass(frozen=True)
class OptionDay:
    """One trading day of Nifty option prices from NSE's F&O file; empty on a holiday."""

    day: date
    bars: tuple[DailyContractBar, ...]
    holiday: bool
    fetched_at: datetime


@dataclass(frozen=True)
class AgentEvent:
    """One append-only journal entry of the options agent: a run's snapshot or a switch change."""

    at: datetime
    kind: str
    body: dict[str, Any]


@dataclass(frozen=True)
class Candle:
    """One bar of a price chart; `at` is the bar's start, in the market's time."""

    at: datetime
    open: float
    high: float
    low: float
    close: float
    volume: float


@dataclass(frozen=True)
class ChartSnapshot:
    """A period picked on a chart, with every chosen indicator's value on each bar."""

    id: int | None
    created_at: datetime
    name: str
    symbol: str
    interval: str
    note: str
    body: dict[str, Any]
