"""The reasons behind a stock's confidence, in plain words. Pure."""

from steady.constants import (
    DEMERGER_DROP_PCT,
    GOOD_CHANCE_PCT,
    HIGH_MIN_LEVEL_PCT,
    KEY_TARGET_PCT,
    MARKET_DEEP,
    MARKET_DEEP_PCT,
    MARKET_DOWN_PCT,
    MARKET_FINE,
)
from steady.core.screen import Odds, chance
from steady.domain import Evidence, ScreenRow
from steady.utils.format import inr

GROUP = {True: "steady businesses", False: "all stocks"}


def build_evidence(
    row: ScreenRow, market: str, market_below: float, odds: Odds
) -> tuple[Evidence, ...]:
    year = chance(odds, KEY_TARGET_PCT, 12) if odds.events else None
    past = (
        f"{odds.events} past falls like this ({GROUP[odds.steady_only]}): "
        f"{chance(odds, KEY_TARGET_PCT, 3).pct:.0f}% rose 20% within 3 months, "
        f"{chance(odds, KEY_TARGET_PCT, 6).pct:.0f}% within 6 months and "
        f"{year.pct:.0f}% within a year (likely range {year.low:.0f}-{year.high:.0f}%); "
        f"{odds.fell_further_12m_pct:.0f}% fell another 20% first."
        if year
        else "No past fall like this to compare with."
    )
    q = row.quality
    business = (
        f"Over {q.years} revenue grew {q.revenue_growth_pct:.0f}% a year and profit "
        f"{q.profit_growth_pct:.0f}% a year, with no falling year."
        if q.passes
        else "; ".join(q.reasons) + "."
    )
    return (
        Evidence(
            "The whole market is in a fall",
            market != MARKET_FINE,
            f"Nifty is {market_below:.1f}% below its 1-year high; a market-wide fall "
            f"starts at {MARKET_DOWN_PCT:.0f}%.",
        ),
        Evidence(
            f"The market fall is deep ({MARKET_DEEP_PCT:.0f}% or more)",
            market == MARKET_DEEP,
            "This is the case with the best record in both test periods.",
        ),
        Evidence(
            f"The stock has fallen {HIGH_MIN_LEVEL_PCT:.0f}% or more",
            row.level >= HIGH_MIN_LEVEL_PCT,
            f"It is {row.below_pct:.1f}% below its 1-year high of {inr(row.year_high)}.",
        ),
        Evidence("A steady, growing business", q.passes, business),
        Evidence(
            "No sign of a demerger or split",
            row.worst_day_pct < DEMERGER_DROP_PCT,
            f"Its biggest one-day drop in the last year was {row.worst_day_pct:.0f}%.",
        ),
        Evidence(
            "Similar falls usually rose 20% within a year",
            bool(year and year.pct >= GOOD_CHANCE_PCT),
            past,
        ),
    )
