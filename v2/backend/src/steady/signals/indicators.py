"""Plain indicator maths on lists of floats (oldest first). The last value is the latest."""

import itertools
from collections.abc import Sequence


def ema(values: Sequence[float], length: int) -> float:
    """Exponential average of the whole series, seeded with the first value."""
    alpha = 2 / (length + 1)
    out = values[0]
    for value in values[1:]:
        out = alpha * value + (1 - alpha) * out
    return out


def sma(values: Sequence[float], length: int) -> float:
    window = values[-length:]
    return sum(window) / len(window)


def rsi(values: Sequence[float], length: int) -> float:
    """Wilder's RSI; 50 when there is no movement, 100 when there are only gains."""
    gains = losses = 0.0
    alpha = 1 / length
    for before, now in itertools.pairwise(values):
        change = now - before
        gains = alpha * max(change, 0) + (1 - alpha) * gains
        losses = alpha * max(-change, 0) + (1 - alpha) * losses
    if losses == 0:
        return 50.0 if gains == 0 else 100.0
    return 100 - 100 / (1 + gains / losses)


def atr(
    highs: Sequence[float], lows: Sequence[float], closes: Sequence[float], length: int
) -> float:
    """Wilder's average true range."""
    out = highs[0] - lows[0]
    alpha = 1 / length
    for i in range(1, len(closes)):
        true_range = max(
            highs[i] - lows[i], abs(highs[i] - closes[i - 1]), abs(lows[i] - closes[i - 1])
        )
        out = alpha * true_range + (1 - alpha) * out
    return out


def pct_change(old: float, new: float) -> float:
    return (new / old - 1) * 100
