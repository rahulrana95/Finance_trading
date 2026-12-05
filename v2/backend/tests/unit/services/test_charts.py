"""Chart prices are cached briefly; recorded periods are saved, listed and deleted."""

from datetime import UTC, datetime, timedelta

import pytest

from steady.adapters.memory import MemoryStore
from steady.domain import ChartSnapshot, Listing
from steady.ports import CandleError
from steady.services.charts import ChartService
from tests.support import FakeCandles

NOW = datetime(2026, 12, 5, 9, 0, tzinfo=UTC)


class Clock:
    def __init__(self) -> None:
        self.now = NOW

    def __call__(self) -> datetime:
        return self.now


def service(source: FakeCandles | None = None):
    clock = Clock()
    fake = source or FakeCandles()
    return (
        ChartService(fake, MemoryStore(), clock, [Listing("TITAN", "Titan", "Consumer")]),
        fake,
        clock,
    )


def test_symbols_are_the_indices_then_the_stocks():
    charts, _, _ = service()
    assert charts.symbols[0] == ("^NSEI", "Nifty 50", "index")
    assert charts.symbols[-1] == ("TITAN", "Titan", "stock")
    assert charts.known("TITAN")
    assert charts.known("^NSEBANK")
    assert not charts.known("ZZZ")
    assert charts.interval_ok("5m")
    assert not charts.interval_ok("2m")
    assert (charts.source_name, charts.live) == ("Fake candles", False)


def test_intraday_bars_are_cached_for_seconds_and_daily_for_minutes():
    charts, fake, clock = service()
    charts.candles("TITAN", "5m")
    charts.candles("TITAN", "5m")
    charts.candles("TITAN", "1d")
    assert fake.calls == [("TITAN", "5m"), ("TITAN", "1d")]
    clock.now += timedelta(seconds=21)
    charts.candles("TITAN", "5m")
    charts.candles("TITAN", "1d")
    assert fake.calls[-1] == ("TITAN", "5m")
    clock.now += timedelta(minutes=5)
    charts.candles("TITAN", "1d")
    assert fake.calls[-1] == ("TITAN", "1d")


def test_a_failing_source_raises():
    charts, _, _ = service(FakeCandles({"TITAN": None}))
    with pytest.raises(CandleError):
        charts.candles("TITAN", "1d")


def test_snapshots_are_saved_found_and_deleted():
    charts, _, _ = service()
    body = {"indicators": [], "columns": ["close"], "periods": [{"start": 1, "end": 2, "rows": []}]}
    first = charts.save(ChartSnapshot(None, NOW, "a", "TITAN", "1d", "", body))
    second = charts.save(ChartSnapshot(None, NOW, "b", "TITAN", "1d", "", body))
    assert [s.id for s in charts.snapshots()] == [second.id, first.id]
    assert charts.snapshot(first.id or 0) == first
    assert charts.delete(first.id or 0) is True
    assert charts.snapshot(first.id or 0) is None
    assert charts.delete(first.id or 0) is False
