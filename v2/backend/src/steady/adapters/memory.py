"""In-memory store, used when no database is set. Lost on restart."""

from dataclasses import replace
from datetime import date, datetime

from steady.core.quality import Financials
from steady.domain import (
    AgentEvent,
    ChartSnapshot,
    IndexList,
    Logo,
    OptionDay,
    Screen,
    StoredPrices,
)


class MemoryStore:
    def __init__(self) -> None:
        self._screen: Screen | None = None
        self._prices: dict[str, StoredPrices] = {}
        self._financials: dict[str, tuple[Financials, datetime]] = {}
        self._indices: dict[str, IndexList] = {}
        self._logos: dict[str, Logo] = {}
        self._option_days: dict[date, OptionDay] = {}
        self._events: list[AgentEvent] = []
        self._snapshots: list[ChartSnapshot] = []
        self._next_snapshot = 1

    def save_screen(self, screen: Screen) -> None:
        self._screen = screen

    def latest_screen(self) -> Screen | None:
        return self._screen

    def stored_prices(self, symbol: str) -> StoredPrices | None:
        return self._prices.get(symbol)

    def save_prices(self, symbol: str, prices: StoredPrices) -> None:
        self._prices[symbol] = prices

    def stored_financials(self, symbol: str) -> tuple[Financials, datetime] | None:
        return self._financials.get(symbol)

    def save_financials(self, symbol: str, financials: Financials, fetched_at: datetime) -> None:
        self._financials[symbol] = (financials, fetched_at)

    def stored_indices(self) -> list[IndexList]:
        return list(self._indices.values())

    def save_index(self, index: IndexList) -> None:
        self._indices[index.name] = index

    def stored_logo(self, symbol: str) -> Logo | None:
        return self._logos.get(symbol)

    def save_logo(self, symbol: str, logo: Logo) -> None:
        self._logos[symbol] = logo

    def stored_option_days(self) -> list[OptionDay]:
        return [self._option_days[d] for d in sorted(self._option_days)]

    def save_option_day(self, option_day: OptionDay) -> None:
        self._option_days[option_day.day] = option_day

    def agent_events(self, kind: str) -> list[AgentEvent]:
        return [e for e in self._events if e.kind == kind]

    def append_agent_event(self, event: AgentEvent) -> None:
        self._events.append(event)

    def close(self) -> None:
        """Nothing to release."""

    def save_chart_snapshot(self, snapshot: ChartSnapshot) -> ChartSnapshot:
        saved = replace(snapshot, id=self._next_snapshot)
        self._next_snapshot += 1
        self._snapshots.append(saved)
        return saved

    def chart_snapshots(self) -> list[ChartSnapshot]:
        return list(reversed(self._snapshots))

    def delete_chart_snapshot(self, snapshot_id: int) -> bool:
        kept = [s for s in self._snapshots if s.id != snapshot_id]
        found = len(kept) < len(self._snapshots)
        self._snapshots = kept
        return found
