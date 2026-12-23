"""Buy and exit rules per horizon. Each sees completed daily bars plus the live price.

These are starting rules to be MEASURED by the paper book, not proven edges:
- short: a 10-day breakout in an uptrend, RSI strong but not stretched;
- medium: a pullback to the 20-day average inside a strong 3-month trend;
- long: 6-month momentum near the 1-year high while the market is in an uptrend
  (closest to what the large-cap study found, strategies/large_cap_combos/).
"""

from collections.abc import Sequence
from dataclasses import dataclass
from typing import Protocol

from steady.constants import (
    ATR_DAYS,
    EMA_FAST,
    EMA_MID,
    EMA_SLOW,
    HORIZON_LONG,
    HORIZON_MEDIUM,
    HORIZON_SHORT,
    LONG_MIN_MOMENTUM_PCT,
    LONG_MOMENTUM_DAYS,
    LONG_NEAR_HIGH_PCT,
    LONG_SKIP_DAYS,
    LONG_STOP_PCT,
    LONG_TARGET_PCT,
    MEDIUM_MIN_RISE_PCT,
    MEDIUM_PULLBACK_PCT,
    MEDIUM_RISE_DAYS,
    MEDIUM_RSI_BAND,
    MEDIUM_STOP_ATR,
    MEDIUM_TARGET_R,
    RSI_DAYS,
    SHORT_BREAKOUT_DAYS,
    SHORT_RSI_BAND,
    SHORT_STOP_ATR,
    SHORT_TARGET_R,
    YEAR_DAYS,
)
from steady.domain import Candle
from steady.signals.indicators import atr, ema, pct_change, rsi, sma
from steady.signals.model import Setup


@dataclass(frozen=True)
class View:
    """Completed daily bars (oldest first) and today's live price."""

    bars: Sequence[Candle]
    price: float
    market_up: bool

    @property
    def closes(self) -> list[float]:
        return [b.close for b in self.bars] + [self.price]

    def atr(self) -> float:
        return atr(
            [b.high for b in self.bars],
            [b.low for b in self.bars],
            [b.close for b in self.bars],
            ATR_DAYS,
        )


class Rule(Protocol):
    horizon: str

    def setup(self, view: View) -> Setup | None: ...
    def exit_signal(self, view: View) -> str | None: ...


def _within(value: float, band: tuple[float, float]) -> bool:
    return band[0] <= value <= band[1]


class ShortBreakout:
    horizon = HORIZON_SHORT
    min_bars = EMA_MID + SHORT_BREAKOUT_DAYS

    def setup(self, view: View) -> Setup | None:
        if len(view.bars) < self.min_bars:
            return None
        closes, price = view.closes, view.price
        fast, mid, strength = ema(closes, EMA_FAST), ema(closes, EMA_MID), rsi(closes, RSI_DAYS)
        prior_high = max(b.high for b in view.bars[-SHORT_BREAKOUT_DAYS:])
        if not (price > prior_high and price > fast > mid and _within(strength, SHORT_RSI_BAND)):
            return None
        stop = price - SHORT_STOP_ATR * view.atr()
        return Setup(
            self.horizon,
            stop,
            price + SHORT_TARGET_R * (price - stop),
            (
                f"Broke above its {SHORT_BREAKOUT_DAYS}-day high ({prior_high:,.2f})",
                f"Above its {EMA_FAST}- and {EMA_MID}-day averages",
                f"RSI {strength:.0f}",
            ),
        )

    def exit_signal(self, view: View) -> str | None:
        if view.price < ema(view.closes, EMA_FAST):
            return f"Fell below its {EMA_FAST}-day average"
        return None


class MediumPullback:
    horizon = HORIZON_MEDIUM
    min_bars = EMA_SLOW

    def setup(self, view: View) -> Setup | None:
        if len(view.bars) < self.min_bars:
            return None
        closes, price = view.closes, view.price
        fast, mid, slow = ema(closes, EMA_FAST), ema(closes, EMA_MID), ema(closes, EMA_SLOW)
        rise = pct_change(closes[-MEDIUM_RISE_DAYS - 1], price)
        strength = rsi(closes, RSI_DAYS)
        near_fast = abs(pct_change(fast, price)) <= MEDIUM_PULLBACK_PCT
        trend = mid > slow and price > mid and rise >= MEDIUM_MIN_RISE_PCT
        if not (trend and near_fast and _within(strength, MEDIUM_RSI_BAND)):
            return None
        stop = price - MEDIUM_STOP_ATR * view.atr()
        return Setup(
            self.horizon,
            stop,
            price + MEDIUM_TARGET_R * (price - stop),
            (
                f"Up {rise:.0f}% in 3 months, {EMA_MID}-day average above {EMA_SLOW}-day",
                f"Pulled back to its {EMA_FAST}-day average",
                f"RSI {strength:.0f}",
            ),
        )

    def exit_signal(self, view: View) -> str | None:
        if view.price < ema(view.closes, EMA_MID):
            return f"Fell below its {EMA_MID}-day average"
        return None


class LongMomentum:
    horizon = HORIZON_LONG
    min_bars = YEAR_DAYS + 1

    def setup(self, view: View) -> Setup | None:
        if len(view.bars) < self.min_bars or not view.market_up:
            return None
        closes, price = view.closes, view.price
        momentum = pct_change(closes[-LONG_MOMENTUM_DAYS - 1], closes[-LONG_SKIP_DAYS - 1])
        high = max(b.high for b in view.bars[-YEAR_DAYS:])
        from_high = pct_change(high, price)
        if not (
            momentum >= LONG_MIN_MOMENTUM_PCT
            and from_high >= -LONG_NEAR_HIGH_PCT
            and price > sma(closes, EMA_SLOW)
        ):
            return None
        return Setup(
            self.horizon,
            price * (1 - LONG_STOP_PCT / 100),
            price * (1 + LONG_TARGET_PCT / 100),
            (
                f"Up {momentum:.0f}% over 6 months (skipping the last month)",
                f"{-from_high:.0f}% below its 1-year high",
                f"Above its {EMA_SLOW}-day average; Nifty in an uptrend",
            ),
        )

    def exit_signal(self, view: View) -> str | None:
        if view.price < sma(view.closes, EMA_SLOW):
            return f"Fell below its {EMA_SLOW}-day average"
        return None


RULES: tuple[Rule, ...] = (ShortBreakout(), MediumPullback(), LongMomentum())
