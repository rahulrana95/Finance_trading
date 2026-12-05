"""Chart prices with a short cache (many viewers, one fetch), and recorded chart periods."""

from datetime import datetime, timedelta
from threading import Lock

from steady.clock import Clock
from steady.constants import (
    CHART_INDICES,
    CHART_INTERVALS,
    DAILY_CACHE_SECONDS,
    INTRADAY_CACHE_SECONDS,
)
from steady.domain import Candle, ChartSnapshot, Listing
from steady.ports import CandleSource, Store

DAILY = ("1d", "1wk")


class ChartService:
    def __init__(
        self, source: CandleSource, store: Store, clock: Clock, universe: list[Listing]
    ) -> None:
        self._source, self._store, self._clock = source, store, clock
        indices = [(s, n, "index") for s, n in CHART_INDICES]
        self.symbols = indices + [(x.symbol, x.name, "stock") for x in universe]
        self._known = {s for s, _, _ in self.symbols}
        self._cache: dict[tuple[str, str], tuple[datetime, list[Candle]]] = {}
        self._lock = Lock()

    @property
    def source_name(self) -> str:
        return self._source.name

    @property
    def live(self) -> bool:
        return self._source.live

    def known(self, symbol: str) -> bool:
        return symbol in self._known

    @staticmethod
    def interval_ok(interval: str) -> bool:
        return interval in CHART_INTERVALS

    def candles(self, symbol: str, interval: str) -> list[Candle]:
        """Raises CandleError when the source fails and nothing fresh is cached."""
        key, now = (symbol, interval), self._clock()
        seconds = DAILY_CACHE_SECONDS if interval in DAILY else INTRADAY_CACHE_SECONDS
        with self._lock:
            found = self._cache.get(key)
        if found and now - found[0] < timedelta(seconds=seconds):
            return found[1]
        bars = self._source.candles(symbol, interval)
        with self._lock:
            self._cache[key] = (now, bars)
        return bars

    def save(self, snapshot: ChartSnapshot) -> ChartSnapshot:
        return self._store.save_chart_snapshot(snapshot)

    def snapshots(self) -> list[ChartSnapshot]:
        return self._store.chart_snapshots()

    def snapshot(self, snapshot_id: int) -> ChartSnapshot | None:
        return next((s for s in self.snapshots() if s.id == snapshot_id), None)

    def delete(self, snapshot_id: int) -> bool:
        return self._store.delete_chart_snapshot(snapshot_id)
