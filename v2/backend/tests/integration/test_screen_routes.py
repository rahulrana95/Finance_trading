"""Drawdown Reversion over HTTP: start a scan, read the result, and read prices for charts."""

import time

from steady.domain import IndexMember
from tests.conftest import ClientFactory
from tests.support import PNG, FakeIndices, FakeLogos, FakePrices, closes

FLAT = closes([100.0] * 400)
FELL = closes([100.0] * 130 + [70.0] + [84.0] * 126 + [91.0] * 130 + [100.0] * 12 + [75.0])
ROW_KEYS = {
    "symbol", "name", "industry", "lastPrice", "priceAsOf", "yearHigh", "belowPct", "level",
    "ownFalls", "ownHigherAfterYear", "ownFallsWithYear", "ownRecovery", "worstDayPct", "quality",
    "confidence",
    "evidence", "marketCap", "size", "tradedValue", "volume", "why",
}  # fmt: skip
ODDS_KEYS = {
    "level", "market", "steadyOnly", "events", "eventsWithYear", "higherAfter12mPct",
    "fellFurtherPct", "chances", "recovery",
}  # fmt: skip
CHANCE_KEYS = {"targetPct", "months", "hits", "total", "pct", "low", "high"}


def test_before_any_screen_there_is_nothing_to_show(make_client: ClientFactory):
    body = make_client(None).get("/api/algos/drawdown-reversion/latest").json()
    assert body == {"running": False, "error": None, "screen": None}


def test_a_screen_runs_in_the_background_and_can_then_be_read(make_client: ClientFactory):
    client = make_client(None, FakePrices({"TITAN": FELL, "ICICIBANK": FELL}, default=FLAT))
    started = client.post("/api/algos/drawdown-reversion")
    assert started.status_code == 202
    assert started.json() == {"running": True, "error": None, "screen": None}
    body = client.get("/api/algos/drawdown-reversion/latest").json()
    assert (body["running"], body["error"]) == (False, None)
    screen = body["screen"]
    assert (screen["universe"], screen["priced"], screen["market"]) == (501, 501, "fine")
    assert [r["symbol"] for r in screen["rows"]] == ["ICICIBANK", "TITAN"]
    assert set(screen["rows"][0]) == ROW_KEYS
    assert len(screen["odds"]) == 36
    assert set(screen["odds"][0]["chances"][0]) == CHANCE_KEYS
    assert set(screen["rows"][0]["ownRecovery"][0]) == {
        "years",
        "times",
        "back",
        "avgMonths",
        "fastestMonths",
        "slowestMonths",
        "rose20Pct",
        "withYear",
    }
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
    assert client.post("/api/algos/drawdown-reversion").json()["running"] is True
    assert client.get("/api/algos/drawdown-reversion/latest").json() == {
        "running": True,
        "error": None,
        "screen": None,
    }


def test_a_failed_screen_says_why(make_client: ClientFactory):
    client = make_client(None, FakePrices(default=None))
    client.post("/api/algos/drawdown-reversion")
    body = client.get("/api/algos/drawdown-reversion/latest").json()
    assert (body["running"], body["screen"]) == (False, None)
    assert body["error"] == "no prices for ^NSEI"


def test_prices_for_a_chart_can_be_cut_to_dates(make_client: ClientFactory):
    client = make_client(None, FakePrices(default=FLAT))
    every = client.get("/api/prices/TITAN").json()
    assert len(every) == 400
    assert every[-1] == {"day": "2026-11-17", "close": 100.0, "volume": 0.0}
    cut = client.get("/api/prices/TITAN?start=2026-11-10&end=2026-11-12").json()
    assert [c["day"] for c in cut] == ["2026-11-10", "2026-11-11", "2026-11-12"]
    assert len(client.get("/api/prices/^NSEI").json()) == 400


def test_prices_for_an_unknown_or_unavailable_stock(make_client: ClientFactory):
    client = make_client(None, FakePrices({"TITAN": None}, default=FLAT))
    assert client.get("/api/prices/ZZZ").status_code == 404
    failed = client.get("/api/prices/TITAN")
    assert (failed.status_code, failed.json()) == (503, {"detail": "no prices for TITAN"})


def test_only_these_routes_are_published(make_client: ClientFactory):
    paths = make_client(None).get("/api/openapi.json").json()["paths"]
    assert list(paths) == [
        "/api/health",
        "/api/algos/drawdown-reversion/latest",
        "/api/algos/drawdown-reversion",
        "/api/prices/{symbol}",
        "/api/indices",
        "/api/logos/{symbol}",
        "/api/agent",
        "/api/agent/kill-switch",
        "/api/symbols",
        "/api/candles/{symbol}",
        "/api/snapshots",
        "/api/snapshots/{snapshot_id}",
        "/api/signals",
    ]


def test_the_removed_routes_are_gone(make_client: ClientFactory):
    client = make_client(None)
    for path in ("/api/stocks", "/api/runs", "/api/recommendations", "/api/screens/latest"):
        assert client.get(path).status_code == 404


def test_with_the_scheduler_on_a_scan_runs_at_start(make_client: ClientFactory):
    with make_client(None, FakePrices(default=FLAT), scheduler=True) as client:
        deadline = time.monotonic() + 10
        body: dict[str, object] = {}
        while time.monotonic() < deadline:
            body = client.get("/api/algos/drawdown-reversion/latest").json()
            if body["screen"]:
                break
            time.sleep(0.05)
        assert body["screen"] is not None


def test_without_the_scheduler_nothing_runs_by_itself(make_client: ClientFactory):
    with make_client(None) as client:
        assert client.get("/api/algos/drawdown-reversion/latest").json()["screen"] is None


def test_index_lists_with_members(make_client: ClientFactory):
    body = make_client(None).get("/api/indices").json()
    assert [i["name"] for i in body][:2] == ["Nifty 50", "Nifty Next 50"]
    assert body[0] == {
        "name": "Nifty 50",
        "group": "Broad",
        "fetchedAt": "2026-11-17T10:00:00Z",
        "members": [
            {
                "symbol": "TITAN",
                "company": "Titan Company Ltd.",
                "industry": "Consumer Durables",
                "isin": "INE280A01028",
                "lot": None,
            }
        ],
    }
    assert body[-1]["name"] == "F&O stocks"


def test_fno_lot_sizes_reach_the_app(make_client: ClientFactory):
    lots: dict[str, list[IndexMember] | None] = {
        "fo_mktlots": [IndexMember("TITAN", "TITAN COMPANY", "", "", 175)]
    }
    body = make_client(None, indices=FakeIndices(lots)).get("/api/indices").json()
    assert body[-1]["members"][0]["lot"] == 175


def test_a_logo_is_served_from_the_app_with_a_week_of_caching(make_client: ClientFactory):
    client = make_client(None, logos=FakeLogos({"INFY": None}))
    found = client.get("/api/logos/TITAN")
    assert found.status_code == 200
    assert found.content == PNG
    assert found.headers["content-type"] == "image/png"
    assert found.headers["cache-control"] == "public, max-age=604800"
    assert client.get("/api/logos/INFY").status_code == 404  # no website
    assert client.get("/api/logos/NOTASTOCK").status_code == 404
