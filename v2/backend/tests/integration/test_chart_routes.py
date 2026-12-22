"""Charts API: symbols, bars and recorded periods."""

from datetime import UTC, datetime
from typing import Any

from steady.domain import Candle
from tests.conftest import ClientFactory
from tests.support import FakeCandles

BAR = Candle(datetime(2026, 12, 4, 3, 45, tzinfo=UTC), 100, 110, 95, 105, 1000)


def body(
    rows: list[list[float | None]] | None = None,
    columns: tuple[str, ...] = ("time", "close", "MACD.dif"),
) -> dict[str, Any]:
    return {
        "name": " MACD crossing up ",
        "symbol": "^NSEI",
        "interval": "1d",
        "note": "first try",
        "body": {
            "indicators": [
                {"name": "MACD", "params": [12, 26, 9], "figures": ["dif", "dea", "macd"]}
            ],
            "columns": list(columns),
            "periods": [
                {
                    "start": 1,
                    "end": 2,
                    "rows": rows if rows is not None else [[1, 105.0, None], [2, 106.0, 0.4]],
                },
                {"start": 5, "end": 6, "rows": [[5, 99.0, -0.2]]},
            ],
        },
    }


def test_symbols_and_bars(make_client: ClientFactory):
    client = make_client(None, candles=FakeCandles({"^NSEI": [BAR]}))
    symbols = client.get("/api/symbols").json()
    assert symbols[0] == {"symbol": "^NSEI", "name": "Nifty 50", "kind": "index"}
    assert len(symbols) > 400
    answer = client.get("/api/candles/^NSEI?interval=5m").json()
    assert answer == {
        "symbol": "^NSEI",
        "interval": "5m",
        "source": "Fake candles",
        "live": False,
        "candles": [
            {"t": 1796355900000, "o": 100.0, "h": 110.0, "l": 95.0, "c": 105.0, "v": 1000.0}
        ],
    }
    assert client.get("/api/candles/^NSEI").json()["interval"] == "1d"


def test_bad_bar_requests(make_client: ClientFactory):
    client = make_client(None, candles=FakeCandles({"TITAN": None}))
    assert client.get("/api/candles/ZZZ").status_code == 404
    assert client.get("/api/candles/^NSEI?interval=2m").status_code == 422
    failed = client.get("/api/candles/TITAN")
    assert (failed.status_code, failed.json()["detail"]) == (
        503,
        "Could not fetch chart prices for TITAN",
    )


def test_recorded_periods_are_saved_read_listed_and_deleted(make_client: ClientFactory):
    client = make_client(None)
    assert client.get("/api/snapshots").json() == []
    saved = client.post("/api/snapshots", json=body())
    assert saved.status_code == 201
    summary = saved.json()
    assert summary["name"] == "MACD crossing up"
    assert (summary["periods"], summary["bars"], summary["createdAt"]) == (
        2,
        3,
        "2026-11-17T10:00:00Z",
    )
    full = client.get(f"/api/snapshots/{summary['id']}").json()
    assert full["body"]["indicators"][0] == {
        "name": "MACD",
        "params": [12.0, 26.0, 9.0],
        "figures": ["dif", "dea", "macd"],
    }
    assert full["body"]["periods"][0]["rows"][0] == [1.0, 105.0, None]
    assert [s["id"] for s in client.get("/api/snapshots").json()] == [summary["id"]]
    assert client.delete(f"/api/snapshots/{summary['id']}").status_code == 204
    assert client.get(f"/api/snapshots/{summary['id']}").status_code == 404
    assert client.delete(f"/api/snapshots/{summary['id']}").status_code == 404


def test_bad_recordings_are_refused(make_client: ClientFactory):
    client = make_client(None)
    assert client.post("/api/snapshots", json=body() | {"symbol": "ZZZ"}).status_code == 404
    assert client.post("/api/snapshots", json=body() | {"interval": "2m"}).status_code == 422
    short = client.post("/api/snapshots", json=body(rows=[[1, 2]]))
    assert short.status_code == 422
    assert "one value per column" in short.text
    backwards = body()
    backwards["body"]["periods"][0] |= {"start": 9, "end": 2}
    assert "end after it starts" in client.post("/api/snapshots", json=backwards).text
    huge = body(rows=[[1, 2.0, 3.0]] * 5_001)
    assert "at most 5000 bars" in client.post("/api/snapshots", json=huge).text
