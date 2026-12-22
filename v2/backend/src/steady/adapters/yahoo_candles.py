"""Chart bars (open, high, low, close, volume) from Yahoo's chart API, at any interval.

Delayed and unofficial: fine for looking at charts, not for trading decisions. A real-time
source (Dhan) replaces it behind the same CandleSource port.
"""

import time
from collections.abc import Callable
from datetime import datetime
from typing import Any

import httpx2 as httpx

from steady.adapters.yahoo import MARKET_TZ, ticker
from steady.constants import CHART_HISTORY_START, CHART_INTERVALS, YAHOO_DELAYED_NAME, YAHOO_URL
from steady.domain import Candle
from steady.ports import CandleError

DAY = 86_400


def parse_candles(payload: Any, *, daily: bool = False) -> list[Candle]:  # noqa: ANN401
    """Bars with all four prices; rows Yahoo leaves empty are skipped, repeats keep the last.
    Daily and weekly bars are dated at the start of their day (Yahoo stamps the last one
    with the time of its last trade)."""
    try:
        result = payload["chart"]["result"][0]
        quote = result["indicators"]["quote"][0]
        rows = zip(
            result["timestamp"],
            quote["open"],
            quote["high"],
            quote["low"],
            quote["close"],
            quote.get("volume") or [None] * len(result["timestamp"]),
            strict=True,
        )
        bars: dict[datetime, Candle] = {}
        for stamp, o, h, low, c, v in rows:
            if None in (o, h, low, c):
                continue
            at = datetime.fromtimestamp(stamp, MARKET_TZ)
            if daily:
                at = at.replace(hour=0, minute=0, second=0, microsecond=0)
            bars[at] = Candle(at, float(o), float(h), float(low), float(c), float(v or 0))
    except (KeyError, IndexError, TypeError, ValueError) as error:
        raise CandleError("Unexpected response from the price source") from error
    if not bars:
        raise CandleError("The price source returned no prices")
    return [bars[at] for at in sorted(bars)]


class YahooCandles:
    name = YAHOO_DELAYED_NAME
    live = False

    def __init__(self, client: httpx.Client, now: Callable[[], float] = time.time) -> None:
        self._client = client
        self._now = now

    def candles(self, symbol: str, interval: str) -> list[Candle]:
        step, span = CHART_INTERVALS[interval]
        # Yahoo thins "range=max" out to monthly bars, so long history asks by dates instead
        params: dict[str, str | int] = (
            {"interval": step, "period1": CHART_HISTORY_START, "period2": int(self._now()) + DAY}
            if span == "max"
            else {"interval": step, "range": span}
        )
        try:
            response = self._client.get(YAHOO_URL.format(symbol=ticker(symbol)), params=params)
            response.raise_for_status()
            return parse_candles(response.json(), daily=span == "max")
        except (httpx.HTTPError, ValueError) as error:
            raise CandleError(f"Could not fetch chart prices for {symbol}") from error
