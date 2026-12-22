"""Why did a stock fall? Rules on public numbers only, no AI. Pure functions.

The fall from the 1-year high is set against four things anyone can check:
  1. the market (Nifty) over the same days,
  2. the stock's own industry (median of its peers in the list) over the same days,
  3. its latest quarterly results against the same quarter a year earlier,
  4. its largest one-day drops and the volume on those days (a big drop on heavy volume is
     usually news: results, an order, a rule change; the date says where to look).
The main cause is the first of these that holds, in that order of evidence strength.
"""

from bisect import bisect_right
from collections.abc import Sequence
from dataclasses import dataclass
from datetime import date
from statistics import median

from steady.constants import (
    BIG_DROPS,
    CAUSE_EARNINGS,
    CAUSE_SECTOR,
    CAUSE_SHOCK,
    CAUSE_VALUATION,
    LARGE_CAP_RANK,
    LIQUIDITY_DAYS,
    MID_CAP_RANK,
    NORMAL_VOLUME_DAYS,
    PROFIT_HIT_PCT,
    QUARTERS_A_YEAR,
    REVENUE_HIT_PCT,
    SCREEN_WINDOW_DAYS,
    SECTOR_SHARE,
    SHOCK_DROP_PCT,
    SIZE_LARGE,
    SIZE_MID,
    SIZE_SMALL,
)


@dataclass(frozen=True)
class Drop:
    """One large one-day fall: the day, how much, and volume against the 50 days before."""

    day: str
    pct: float
    volume_times: float | None


@dataclass(frozen=True)
class FallWhy:
    peak_day: str
    peak_price: float
    nifty_pct: float | None  # Nifty's change over the same days
    sector_pct: float | None  # median change of its industry peers over the same days
    sector_peers: int
    quarter: str  # the latest quarter's end date, "" when unknown
    revenue_yoy_pct: float | None  # latest quarter against the same quarter a year earlier
    profit_yoy_pct: float | None
    drops: tuple[Drop, ...]
    cause: str


def close_on(days: Sequence[date], closes: Sequence[float], day: date) -> float | None:
    """The close on `day` or the last trading day before it; None before the first day."""
    i = bisect_right(days, day)
    return closes[i - 1] if i else None


def change_pct(start: float | None, end: float | None) -> float | None:
    if start is None or end is None or start <= 0:
        return None
    return round((end / start - 1) * 100, 1)


def peak_index(closes: Sequence[float], window: int = SCREEN_WINDOW_DAYS) -> int:
    """The day of the highest close in the last year (the latest one on a tie)."""
    start = max(0, len(closes) - window)
    best = start
    for i in range(start, len(closes)):
        if closes[i] >= closes[best]:
            best = i
    return best


def yoy_pct(values: Sequence[float | None]) -> float | None:
    """The latest quarter against the same quarter a year earlier (four quarters back).
    None when either is missing, or the year-ago figure is a loss."""
    if len(values) <= QUARTERS_A_YEAR:
        return None
    then, now = values[-QUARTERS_A_YEAR - 1], values[-1]
    if then is None or now is None or then <= 0:
        return None
    return round((now / then - 1) * 100, 1)


def big_drops(
    days: Sequence[date], closes: Sequence[float], volumes: Sequence[float], since: int
) -> tuple[Drop, ...]:
    """The largest one-day falls after `since`, biggest first."""
    found = []
    for i in range(max(since, 0) + 1, len(closes)):
        pct = (closes[i] / closes[i - 1] - 1) * 100
        if pct >= 0:
            continue
        before = [v for v in volumes[max(0, i - NORMAL_VOLUME_DAYS) : i] if v > 0]
        normal = sum(before) / len(before) if before else 0.0
        times = round(volumes[i] / normal, 1) if normal and volumes[i] > 0 else None
        found.append(Drop(days[i].isoformat(), round(pct, 1), times))
    return tuple(sorted(found, key=lambda d: d.pct)[:BIG_DROPS])


def main_cause(
    fall_pct: float,
    sector_pct: float | None,
    revenue_yoy: float | None,
    profit_yoy: float | None,
    drops: Sequence[Drop],
) -> str:
    """Sector-wide first, then weaker results, then a one-day shock; otherwise the price cooled
    while the business held up (a lower valuation)."""
    if sector_pct is not None and sector_pct <= -SECTOR_SHARE * fall_pct:
        return CAUSE_SECTOR
    if (profit_yoy is not None and profit_yoy <= -PROFIT_HIT_PCT) or (
        revenue_yoy is not None and revenue_yoy <= -REVENUE_HIT_PCT
    ):
        return CAUSE_EARNINGS
    if drops and drops[0].pct <= -SHOCK_DROP_PCT:
        return CAUSE_SHOCK
    return CAUSE_VALUATION


def liquidity(closes: Sequence[float], volumes: Sequence[float]) -> tuple[float, float]:
    """Average rupees and shares traded a day over the last month."""
    recent = list(zip(closes[-LIQUIDITY_DAYS:], volumes[-LIQUIDITY_DAYS:], strict=True))
    if not recent:
        return 0.0, 0.0
    value = sum(c * v for c, v in recent) / len(recent)
    return round(value, 0), round(sum(v for _, v in recent) / len(recent), 0)


def size_by_rank(caps: dict[str, float]) -> dict[str, str]:
    """Large: the 100 largest by market cap; mid: the next 150; small: the rest."""
    order = sorted(caps, key=lambda s: -caps[s])
    return {
        s: SIZE_LARGE if i < LARGE_CAP_RANK else SIZE_MID if i < MID_CAP_RANK else SIZE_SMALL
        for i, s in enumerate(order)
    }


def sector_change(changes: Sequence[float | None]) -> tuple[float | None, int]:
    known = [c for c in changes if c is not None]
    return (round(median(known), 1), len(known)) if known else (None, 0)
