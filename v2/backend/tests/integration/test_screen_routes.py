"""The screener over HTTP: start a screen, then read the result."""

from tests.conftest import ClientFactory
from tests.support import FakePrices, closes

FLAT = closes([100.0] * 400)
FELL = closes([100.0] * 130 + [70.0] + [84.0] * 126 + [91.0] * 130 + [100.0] * 12 + [75.0])
ROW_KEYS = {
    "symbol", "name", "industry", "lastPrice", "priceAsOf", "yearHigh", "belowPct", "level",
    "ownFalls", "ownHigherAfterYear", "ownFallsWithYear", "worstDayPct", "quality", "confidence",
    "evidence",
}  # fmt: skip
ODDS_KEYS = {
    "level", "market", "steadyOnly", "events", "eventsWithYear", "higherAfter12mPct",
    "fellFurtherPct", "chances",
}  # fmt: skip
CHANCE_KEYS = {"targetPct", "months", "hits", "total", "pct", "low", "high"}


def test_before_any_screen_there_is_nothing_to_show(make_client: ClientFactory):
    body = make_client(None).get("/api/screens/latest").json()
    assert body == {"running": False, "error": None, "screen": None}


def test_a_screen_runs_in_the_background_and_can_then_be_read(make_client: ClientFactory):
    client = make_client(None, FakePrices({"TITAN": FELL, "ICICIBANK": FELL}, default=FLAT))
    started = client.post("/api/screens")
    assert started.status_code == 202
    assert started.json() == {"running": True, "error": None, "screen": None}
    body = client.get("/api/screens/latest").json()
    assert (body["running"], body["error"]) == (False, None)
    screen = body["screen"]
    assert (screen["universe"], screen["priced"], screen["market"]) == (501, 501, "fine")
    assert [r["symbol"] for r in screen["rows"]] == ["ICICIBANK", "TITAN"]
    assert set(screen["rows"][0]) == ROW_KEYS
    assert len(screen["odds"]) == 36
    assert set(screen["odds"][0]["chances"][0]) == CHANCE_KEYS
    assert screen["signals"] == []
    assert set(screen["marketSeries"][0]) == {"day", "close", "belowPct"}
    assert screen["rows"][0]["confidence"] == "low"
    assert set(screen["rows"][0]["evidence"][0]) == {"label", "met", "detail"}
    assert screen["rows"][0]["quality"] == {
        "passes": True,
        "years": "FY2023-FY2026",
        "revenueGrowthPct": 11.9,
        "profitGrowthPct": 14.5,
        "reasons": [],
    }
    assert set(screen["odds"][0]) == ODDS_KEYS


def test_asking_again_while_one_is_running_does_not_start_another(make_client: ClientFactory):
    client = make_client(None, FakePrices(default=FLAT))
    assert client.app.state.screener.start() is True  # type: ignore[attr-defined]
    assert client.post("/api/screens").json()["running"] is True
    assert client.get("/api/screens/latest").json() == {
        "running": True,
        "error": None,
        "screen": None,
    }


def test_a_failed_screen_says_why(make_client: ClientFactory):
    client = make_client(None, FakePrices(default=None))
    client.post("/api/screens")
    body = client.get("/api/screens/latest").json()
    assert (body["running"], body["screen"]) == (False, None)
    assert body["error"] == "no prices for ^NSEI"


def test_prices_for_a_chart_can_be_cut_to_dates(make_client: ClientFactory):
    client = make_client(None, FakePrices(default=FLAT))
    every = client.get("/api/screens/prices/TITAN").json()
    assert len(every) == 400
    assert every[-1] == {"day": "2026-11-17", "close": 100.0}
    cut = client.get("/api/screens/prices/TITAN?start=2026-11-10&end=2026-11-12").json()
    assert [c["day"] for c in cut] == ["2026-11-10", "2026-11-11", "2026-11-12"]
    assert len(client.get("/api/screens/prices/^NSEI").json()) == 400


def test_prices_for_an_unknown_or_unavailable_stock(make_client: ClientFactory):
    client = make_client(None, FakePrices({"TITAN": None}, default=FLAT))
    assert client.get("/api/screens/prices/ZZZ").status_code == 404
    failed = client.get("/api/screens/prices/TITAN")
    assert (failed.status_code, failed.json()) == (503, {"detail": "no prices for TITAN"})
