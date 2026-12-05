"""Is this a steady, growing business? Judged from a few years of annual results. Pure."""

from dataclasses import dataclass
from itertools import pairwise

from steady.constants import (
    QUALITY_MIN_GROWTH_PCT,
    QUALITY_MIN_YEARS,
    QUALITY_PROFIT_DROP_PCT,
    QUALITY_REVENUE_DROP_PCT,
    WHY_CASH,
    WHY_DEBT,
    WHY_LOSS,
    WHY_MISSING,
    WHY_PROFIT_DROP,
    WHY_REVENUE_DROP,
    WHY_SLOW_PROFIT,
    WHY_SLOW_REVENUE,
)


@dataclass(frozen=True)
class Financials:
    """Annual results, oldest year first. Rupee amounts; None where a figure is missing."""

    years: tuple[str, ...]
    revenue: tuple[float | None, ...]
    profit: tuple[float | None, ...]
    cash_flow: tuple[float | None, ...]
    debt: float | None
    equity: float | None
    quarters: tuple[str, ...] = ()  # quarter end dates, oldest first (about five)
    quarter_revenue: tuple[float | None, ...] = ()
    quarter_profit: tuple[float | None, ...] = ()
    shares: float | None = None  # shares outstanding at the last year end


@dataclass(frozen=True)
class Quality:
    passes: bool
    years: str  # e.g. "FY2023-FY2026", empty when there were no results
    revenue_growth_pct: float | None
    profit_growth_pct: float | None
    reasons: tuple[str, ...]  # why it failed; empty when it passes


def growth_pct(first: float, last: float, years: int) -> float | None:
    """Compound growth a year, or None when it cannot be computed (a loss at either end)."""
    if first <= 0 or last <= 0 or years <= 0:
        return None
    return float(((last / first) ** (1 / years) - 1) * 100)


def _fell(values: list[float], pct: float) -> bool:
    return any(b < a * (1 - pct / 100) for a, b in pairwise(values))


def _round(value: float | None) -> float | None:
    return None if value is None else round(value, 1)


def judge(f: Financials, financial: bool) -> Quality:
    """Growing at least 8% a year in revenue and profit, never in a falling year, no losses,
    and (except for lenders) cash-generating with debt below equity."""
    pairs = [
        (r, p) for r, p in zip(f.revenue, f.profit, strict=True) if r is not None and p is not None
    ]
    if len(pairs) < QUALITY_MIN_YEARS:
        return Quality(False, "", None, None, (WHY_MISSING,))
    revenue = [r for r, _ in pairs]
    profit = [p for _, p in pairs]
    span = f"FY{f.years[0]}-FY{f.years[-1]}"
    rev_growth = growth_pct(revenue[0], revenue[-1], len(pairs) - 1)
    prof_growth = growth_pct(profit[0], profit[-1], len(pairs) - 1)
    checks = [
        (min(profit) <= 0, WHY_LOSS),
        (rev_growth is None or rev_growth < QUALITY_MIN_GROWTH_PCT, WHY_SLOW_REVENUE),
        (prof_growth is None or prof_growth < QUALITY_MIN_GROWTH_PCT, WHY_SLOW_PROFIT),
        (_fell(revenue, QUALITY_REVENUE_DROP_PCT), WHY_REVENUE_DROP),
        (_fell(profit, QUALITY_PROFIT_DROP_PCT), WHY_PROFIT_DROP),
    ]
    if not financial:
        positive = sum(1 for c in f.cash_flow if c is not None and c > 0)
        checks.append((positive < len(f.years) - 1, WHY_CASH))
        checks.append((f.debt is not None and f.equity is not None and f.debt > f.equity, WHY_DEBT))
    reasons = tuple(why for failed, why in checks if failed)
    return Quality(not reasons, span, _round(rev_growth), _round(prof_growth), reasons)
