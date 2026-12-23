"""Dhan live prices: instrument list, batches, pacing, and errors that never show the key."""

import json
from datetime import UTC, datetime

import httpx2 as httpx
import pytest

from steady.adapters.dhan_quotes import DhanQuotes, new_dhan_client, parse_scrip_master
from steady.ports import QuoteError

NOW = datetime(2026, 11, 17, 5, 0, tzinfo=UTC)
TOKEN = "secret-token"  # noqa: S105 - a test value
HEAD = (
    "SEM_EXM_EXCH_ID,SEM_SEGMENT,SEM_SMST_SECURITY_ID,"
    "SEM_INSTRUMENT_NAME,SEM_TRADING_SYMBOL,SEM_SERIES\n"
)
MASTER = HEAD + (
    "NSE,E,1333,EQUITY,HDFCBANK,EQ\n"
    "NSE,E,2885,EQUITY,RELIANCE,EQ\n"
    "NSE,E,9999,EQUITY,ODDLOT,BE\n"
    "BSE,E,500180,EQUITY,HDFCBANK,A\n"
    "NSE,D,35000,OPTIDX,NIFTY-Dec2026-25000-CE,NA\n"
)


def client(handler) -> httpx.Client:
    return httpx.Client(transport=httpx.MockTransport(handler))


def feed(prices: dict[int, object], master: str = MASTER, status: int = 200, calls=None):
    def handle(request: httpx.Request) -> httpx.Response:
        if request.method == "GET":
            return httpx.Response(200, text=master)
        body = json.loads(request.content)
        if calls is not None:
            calls.append((body, dict(request.headers)))
        if status != 200:
            return httpx.Response(status, json={"errorMessage": "Invalid token " + TOKEN})
        data = {str(i): prices[i] for i in body["NSE_EQ"] if i in prices}
        return httpx.Response(200, json={"data": {"NSE_EQ": data}, "status": "success"})

    return handle


def test_scrip_master_keeps_nse_equity_eq_series_only():
    assert parse_scrip_master(MASTER) == {"HDFCBANK": 1333, "RELIANCE": 2885}
    with pytest.raises(QuoteError, match="no NSE equities"):
        parse_scrip_master(HEAD)


def test_quotes_send_ids_and_keys_and_skip_unknown_or_bad_prices():
    calls: list[tuple[dict[str, list[int]], dict[str, str]]] = []
    prices = {1333: {"last_price": 1650.5}, 2885: {"last_price": 0}}
    quotes = DhanQuotes(client(feed(prices, calls=calls)), "cid", TOKEN, lambda: NOW)
    got = quotes.quotes(["HDFCBANK", "RELIANCE", "NOTLISTED"])
    assert list(got) == ["HDFCBANK"]
    assert (got["HDFCBANK"].price, got["HDFCBANK"].at) == (1650.5, NOW)
    ((body, headers),) = calls
    assert body == {"NSE_EQ": [1333, 2885]}
    assert (headers["access-token"], headers["client-id"]) == (TOKEN, "cid")
    quotes.quotes(["HDFCBANK"])  # the instrument list is loaded once
    assert len(calls) == 2


def test_more_than_a_thousand_stocks_go_in_paced_batches():
    master = HEAD + "".join(f"NSE,E,{i},EQUITY,S{i},EQ\n" for i in range(1, 1202))
    calls: list[tuple[dict[str, list[int]], dict[str, str]]] = []
    slept: list[float] = []
    quotes = DhanQuotes(
        client(feed({i: {"last_price": 10.0} for i in range(1, 1202)}, master, calls=calls)),
        "cid",
        TOKEN,
        lambda: NOW,
        sleep=slept.append,
    )
    got = quotes.quotes([f"S{i}" for i in range(1, 1202)])
    assert len(got) == 1201
    assert [len(b["NSE_EQ"]) for b, _ in calls] == [1000, 201]
    assert slept == [1.0]


def test_errors_never_contain_the_token():
    refused = DhanQuotes(client(feed({}, status=401)), "cid", TOKEN, lambda: NOW)
    with pytest.raises(QuoteError) as error:
        refused.quotes(["HDFCBANK"])
    assert str(error.value) == "Dhan refused the price request (HTTP 401)"
    assert TOKEN not in str(error.value)

    def junk(request: httpx.Request) -> httpx.Response:
        if request.method == "GET":
            return httpx.Response(200, text=MASTER)
        return httpx.Response(200, json={"status": "failure"})

    with pytest.raises(QuoteError, match="Unexpected answer"):
        DhanQuotes(client(junk), "cid", TOKEN, lambda: NOW).quotes(["HDFCBANK"])

    def down(request: httpx.Request) -> httpx.Response:
        return httpx.Response(503)

    with pytest.raises(QuoteError, match="instrument list"):
        DhanQuotes(client(down), "cid", TOKEN, lambda: NOW).quotes(["HDFCBANK"])


def test_rows_that_are_not_objects_are_skipped():
    quotes = DhanQuotes(client(feed({1333: "oops"})), "cid", TOKEN, lambda: NOW)
    assert quotes.quotes(["HDFCBANK"]) == {}


def test_new_client_has_a_timeout():
    assert new_dhan_client().timeout.read == 20.0
