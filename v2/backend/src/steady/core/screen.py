"""Falls from the 1-year high and what followed them. Pure functions, no I/O."""

from collections import deque
from collections.abc import Iterable, Sequence
from dataclasses import dataclass
from datetime import date, timedelta
from itertools import pairwise

from steady.constants import (
    CONFIDENCE_HIGH,
    CONFIDENCE_LOW,
    CONFIDENCE_MEDIUM,
    DEMERGER_DROP_PCT,
    FURTHER_FALL_PCT,
    HIGH_MIN_LEVEL_PCT,
    HORIZON_DAYS,
    HORIZON_MONTHS,
    KEY_TARGET_PCT,
    MARKET_DEEP,
    MARKET_DEEP_PCT,
    MARKET_DOWN,
    MARKET_DOWN_PCT,
    MARKET_FINE,
    MARKET_STATES,
    MONTH_DAYS,
    RECOVERY_YEARS,
    SCREEN_LEVELS_PCT,
    SCREEN_MIN_HISTORY,
    SCREEN_REARM_PCT,
    SCREEN_WINDOW_DAYS,
    TARGETS_PCT,
    YEAR_DAYS,
    YEAR_LENGTH_DAYS,
)
from steady.core.stats import wilson


@dataclass(frozen=True)
class DipEvent:
    """The first close at least `level` % below the 1-year high, and what came next.

    `best` holds the largest rise from that close within 1, 3, 6 and 12 months; None where
    that much time has not passed yet. `back_days` is how many trading days later it first
    closed at or above that 1-year high again; None while it has not.
    """

    index: int
    level: float
    market: str
    best: tuple[float | None, ...]
    end_12m: float | None
    worst_12m: float | None
    back_days: int | None
    day: date | None = None


@dataclass(frozen=True)
class Recovery:
    """Falls in the last `years` years and how they recovered: how many got back to the old
    1-year high, how long that took in months, and how many rose 20% within a year."""

    years: int
    times: int
    back: int
    avg_months: float | None
    fastest_months: float | None
    slowest_months: float | None
    rose_20_pct: float | None
    with_year: int


@dataclass(frozen=True)
class Chance:
    """How often a rise of `target_pct` came within `months`, with a 95% range."""

    target_pct: float
    months: int
    hits: int
    total: int
    pct: float
    low: float
    high: float


@dataclass(frozen=True)
class Odds:
    """What followed falls of one depth, in one market state, for all stocks or steady ones."""

    level: float
    market: str
    steady_only: bool
    events: int
    events_12m: int
    higher_12m_pct: float
    fell_further_12m_pct: float
    chances: tuple[Chance, ...]
    recovery: tuple[Recovery, ...]


def below_high_series(
    closes: Sequence[float], window: int = SCREEN_WINDOW_DAYS, min_history: int = SCREEN_MIN_HISTORY
) -> list[float | None]:
    """For each day, % below the highest close of the last `window` days (None too early)."""
    out: list[float | None] = []
    highs: deque[int] = deque()  # indexes of closes, largest first
    for t, close in enumerate(closes):
        while highs and closes[highs[-1]] <= close:
            highs.pop()
        highs.append(t)
        if highs[0] <= t - window:
            highs.popleft()
        out.append(None if t + 1 < min_history else (1 - close / closes[highs[0]]) * 100)
    return out


def level_reached(below_pct: float, levels: Sequence[float] = SCREEN_LEVELS_PCT) -> float:
    """The deepest level this fall has reached, or 0 when it has reached none."""
    return max((level for level in levels if below_pct >= level), default=0.0)


def _change(closes: Sequence[float], start: int, picked: float) -> float:
    # Rounded so that an exact 20% rise is not stored as 19.9999...
    return round((picked / closes[start] - 1) * 100, 6)


def _outcome(
    closes: Sequence[float], t: int
) -> tuple[tuple[float | None, ...], float | None, float | None]:
    best = tuple(
        _change(closes, t, max(closes[t + 1 : t + days + 1])) if t + days < len(closes) else None
        for days in HORIZON_DAYS
    )
    if t + YEAR_DAYS >= len(closes):
        return best, None, None
    year = closes[t + 1 : t + YEAR_DAYS + 1]
    return best, _change(closes, t, year[-1]), _change(closes, t, min(year))


def _back_days(closes: Sequence[float], t: int, window: int = SCREEN_WINDOW_DAYS) -> int | None:
    high = max(closes[max(0, t - window + 1) : t + 1])
    return next((k - t for k in range(t + 1, len(closes)) if closes[k] >= high), None)


def dip_events(
    closes: Sequence[float],
    market: Sequence[str],
    levels: Sequence[float] = SCREEN_LEVELS_PCT,
    days: Sequence[date] | None = None,
) -> list[DipEvent]:
    """Every fall with at least a month of prices after it, dated when `days` is given."""
    depths = below_high_series(closes)
    events: list[DipEvent] = []
    armed = dict.fromkeys(levels, True)
    last = dict.fromkeys(levels, -YEAR_DAYS - 1)
    for t, depth in enumerate(depths):
        if depth is None:
            continue
        for level in levels:
            if depth <= SCREEN_REARM_PCT or t - last[level] > YEAR_DAYS:
                armed[level] = True
            if not armed[level] or depth < level:
                continue
            armed[level], last[level] = False, t
            if t + HORIZON_DAYS[0] >= len(closes):
                continue
            best, end, worst = _outcome(closes, t)
            events.append(
                DipEvent(
                    t,
                    level,
                    market[t],
                    best,
                    end,
                    worst,
                    _back_days(closes, t),
                    days[t] if days else None,
                )
            )
    return events


def _share(flags: Sequence[bool]) -> float:
    return round(100 * sum(flags) / len(flags), 1) if flags else 0.0


def _chances(group: list[DipEvent]) -> tuple[Chance, ...]:
    out = []
    for target in TARGETS_PCT:
        for h, months in enumerate(HORIZON_MONTHS):
            seen = [b for e in group if (b := e.best[h]) is not None]
            hits = sum(1 for b in seen if b >= target)
            low, high = wilson(hits, len(seen))
            out.append(
                Chance(
                    target, months, hits, len(seen), _share([b >= target for b in seen]), low, high
                )
            )
    return tuple(out)


def _months(days: float) -> float:
    return round(days / MONTH_DAYS, 1)


def recovery(events: Iterable[DipEvent], as_of: date, years: int) -> Recovery:
    """How the dated falls of the last `years` years before `as_of` recovered."""
    since = as_of - timedelta(days=round(years * YEAR_LENGTH_DAYS))
    group = [e for e in events if e.day is not None and e.day >= since]
    took = [e.back_days for e in group if e.back_days is not None]
    year = [b for e in group if (b := e.best[-1]) is not None]
    return Recovery(
        years=years,
        times=len(group),
        back=len(took),
        avg_months=_months(sum(took) / len(took)) if took else None,
        fastest_months=_months(min(took)) if took else None,
        slowest_months=_months(max(took)) if took else None,
        rose_20_pct=_share([b >= KEY_TARGET_PCT for b in year]) if year else None,
        with_year=len(year),
    )


def recoveries(events: Iterable[DipEvent], as_of: date) -> tuple[Recovery, ...]:
    """Recovery over the last 3, 5 and 10 years."""
    events = list(events)
    return tuple(recovery(events, as_of, years) for years in RECOVERY_YEARS)


def odds_table(
    events: Iterable[DipEvent],
    steady_only: bool,
    as_of: date,
    levels: Sequence[float] = SCREEN_LEVELS_PCT,
) -> list[Odds]:
    """One row per fall depth and market state, from every stock's past falls."""
    events = list(events)
    table = []
    for level in levels:
        for state in MARKET_STATES:
            group = [e for e in events if e.level == level and e.market == state]
            year = [
                (e.end_12m, e.worst_12m)
                for e in group
                if e.end_12m is not None and e.worst_12m is not None
            ]
            table.append(
                Odds(
                    level=level,
                    market=state,
                    steady_only=steady_only,
                    events=len(group),
                    events_12m=len(year),
                    higher_12m_pct=_share([end > 0 for end, _ in year]),
                    fell_further_12m_pct=_share([worst <= -FURTHER_FALL_PCT for _, worst in year]),
                    chances=_chances(group),
                    recovery=recoveries(group, as_of),
                )
            )
    return table


def chance(odds: Odds, target_pct: float, months: int) -> Chance:
    """The cell of an odds row for one target and time."""
    return next(c for c in odds.chances if c.target_pct == target_pct and c.months == months)


def worst_day_pct(closes: Sequence[float], window: int = SCREEN_WINDOW_DAYS) -> float:
    """The biggest one-day fall in the last `window` days, as a positive %."""
    recent = closes[-window - 1 :]
    return max([(1 - b / a) * 100 for a, b in pairwise(recent)] + [0.0])


def market_state(below_pct: float) -> str:
    """How far the index is below its 1-year high, as one of three states."""
    if below_pct >= MARKET_DEEP_PCT:
        return MARKET_DEEP
    return MARKET_DOWN if below_pct >= MARKET_DOWN_PCT else MARKET_FINE


def confidence(level: float, market: str, worst_day: float, steady_business: bool) -> str:
    """High only for the case with the best tested record: a deep market fall, a 25%+ fall,
    and a steady, growing business (the owner's rule).

    Measured on 2015-2020 and 2021-2026 separately (BACKTEST_RESULTS.md, 2026-11-20 and
    2026-12-05): the stock's own past recoveries, size and long-term trend did not change the
    odds, so they are not part of this.
    """
    if market == MARKET_FINE or worst_day >= DEMERGER_DROP_PCT:
        return CONFIDENCE_LOW
    if market == MARKET_DEEP and level >= HIGH_MIN_LEVEL_PCT and steady_business:
        return CONFIDENCE_HIGH
    return CONFIDENCE_MEDIUM
