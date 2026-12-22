"""Chart bars from Yahoo: parsing, long history by dates, and failures."""

from datetime import date
from typing import Any

import httpx2 as httpx
import pytest

from steady.adapters.yahoo_candles import YahooCandles, parse_candles
from steady.ports import CandleError

# 2026-12-04 09:15 and 09:20 IST, then a repeat of 09:20, then an empty row
STAMPS = [1796355900, 1796356200, 1796356200, 1796356500]


def payload(stamps: list[int] = STAMPS, volume: bool = True) -> dict[str, Any]:
    quote: dict[str, list[float | None]] = {
        "open": [10, 11, 11.5, None],
        "high": [12, 13, 13.5, None],
        "low": [9, 10, 10.5, None],
        "close": [11, 12, 12.5, None],
    }
    if volume:
        quote["volume"] = [100, None, 300, None]
    return {"chart": {"result": [{"timestamp": stamps, "indicators": {"quote": [quote]}}]}}


def test_bars_skip_empty_rows_and_keep_the_last_repeat():
    bars = parse_candles(payload())
    assert [(b.at.hour, b.at.minute) for b in bars] == [(9, 15), (9, 20)]
    assert (bars[1].open, bars[1].close, bars[1].volume) == (11.5, 12.5, 300.0)
    assert bars[0].volume == 100.0
    assert parse_candles(payload(volume=False))[0].volume == 0.0


def test_daily_bars_start_at_midnight():
    [bar] = parse_candles(payload(), daily=True)  # same-day rows become one bar, the last
    assert (bar.at.date(), bar.at.hour, bar.at.minute) == (date(2026, 12, 4), 0, 0)
    assert bar.close == 12.5


def test_bad_or_empty_answers_fail():
    with pytest.raises(CandleError, match="Unexpected"):
        parse_candles({"chart": {"result": []}})
    with pytest.raises(CandleError, match="no prices"):
        parse_candles(
            payload(stamps=[STAMPS[3]] * 4)
            | {
                "chart": {
                    "result": [
                        {
                            "timestamp": [1],
                            "indicators": {
                                "quote": [
                                    {"open": [None], "high": [None], "low": [None], "close": [None]}
                                ]
                            },
                        }
                    ]
                }
            }
        )


def test_intraday_asks_for_a_range_and_long_charts_ask_by_dates():
    seen = []

    def handler(request: httpx.Request) -> httpx.Response:
        seen.append(dict(request.url.params))
        return httpx.Response(200, json=payload())

    source = YahooCandles(httpx.Client(transport=httpx.MockTransport(handler)), now=lambda: 1_000)
    assert len(source.candles("^NSEI", "5m")) == 2
    assert len(source.candles("TITAN", "1d")) == 1
    assert seen[0] == {"interval": "5m", "range": "60d"}
    assert seen[1] == {"interval": "1d", "period1": "946684800", "period2": "87400"}
    assert (source.name, source.live) == ("Yahoo Finance (delayed, unofficial)", False)


def test_network_and_status_failures_are_candle_errors():
    def down(request: httpx.Request) -> httpx.Response:
        raise httpx.ConnectError("down", request=request)

    with pytest.raises(CandleError, match="TITAN"):
        YahooCandles(httpx.Client(transport=httpx.MockTransport(down))).candles("TITAN", "1d")
    gone = YahooCandles(httpx.Client(transport=httpx.MockTransport(lambda r: httpx.Response(404))))
    with pytest.raises(CandleError):
        gone.candles("TITAN", "1m")
    junk = YahooCandles(
        httpx.Client(transport=httpx.MockTransport(lambda r: httpx.Response(200, text="<html>")))
    )
    with pytest.raises(CandleError):
        junk.candles("TITAN", "1m")
