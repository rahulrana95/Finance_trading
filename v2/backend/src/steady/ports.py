"""Interfaces the services depend on; adapters implement them."""

from datetime import date, datetime
from typing import Protocol

from steady.core.quality import Financials
from steady.domain import (
    AgentEvent,
    Candle,
    ChartSnapshot,
    Close,
    IndexList,
    IndexMember,
    Logo,
    OptionDay,
    Screen,
    StoredPrices,
)
from steady.signals.model import Quote


class PriceSourceError(Exception):
    """The price source could not give usable prices for a symbol."""


class PriceSource(Protocol):
    name: str
    official: bool

    def daily_closes(self, symbol: str, since: date | None = None) -> list[Close]:
        """Daily closes, oldest first, from `since` or the full history.

        Raises PriceSourceError.
        """
        ...


class FundamentalsError(Exception):
    """The source could not give annual results for a symbol."""


class FundamentalsSource(Protocol):
    def financials(self, symbol: str) -> Financials:
        """The last few years of annual results. Raises FundamentalsError."""
        ...


class IndexSourceError(Exception):
    """The source could not give the member list of an index."""


class IndexSource(Protocol):
    def members(self, key: str) -> list[IndexMember]:
        """The current members of one index (by its file key). Raises IndexSourceError."""
        ...


class OptionDataError(Exception):
    """NSE's F&O file could not be fetched or read."""


class OptionDataSource(Protocol):
    def option_day(self, day: date) -> OptionDay:
        """Nifty option bars for `day` (holiday=True when NSE has no file). Raises
        OptionDataError."""
        ...


class LogoSourceError(Exception):
    """The website or icon source could not be reached."""


class LogoSource(Protocol):
    def website(self, symbol: str) -> str | None:
        """The company's website, or None if it has none listed. Raises LogoSourceError."""
        ...

    def icon(self, website: str) -> tuple[bytes, str] | None:
        """The site's icon and its media type, or None. Raises LogoSourceError."""
        ...


class Store(Protocol):
    """Where screens, saved prices and annual results are kept."""

    def save_screen(self, screen: Screen) -> None: ...
    def latest_screen(self) -> Screen | None: ...
    def stored_prices(self, symbol: str) -> StoredPrices | None: ...
    def save_prices(self, symbol: str, prices: StoredPrices) -> None: ...
    def stored_financials(self, symbol: str) -> tuple[Financials, datetime] | None: ...
    def save_financials(
        self, symbol: str, financials: Financials, fetched_at: datetime
    ) -> None: ...
    def stored_indices(self) -> list[IndexList]: ...
    def save_index(self, index: IndexList) -> None: ...
    def stored_logo(self, symbol: str) -> Logo | None: ...
    def save_logo(self, symbol: str, logo: Logo) -> None: ...
    def stored_option_days(self) -> list[OptionDay]: ...
    def save_option_day(self, option_day: OptionDay) -> None: ...
    def agent_events(self, kind: str) -> list[AgentEvent]: ...
    def append_agent_event(self, event: AgentEvent) -> None: ...
    def save_chart_snapshot(self, snapshot: ChartSnapshot) -> ChartSnapshot: ...
    def chart_snapshots(self) -> list[ChartSnapshot]: ...
    def delete_chart_snapshot(self, snapshot_id: int) -> bool: ...
    def close(self) -> None: ...


class CandleError(Exception):
    """Chart prices could not be fetched."""


class CandleSource(Protocol):
    """Chart bars for one stock or index at one interval, oldest first."""

    name: str
    live: bool  # True for a real-time feed; False for delayed prices

    def candles(self, symbol: str, interval: str) -> list[Candle]: ...


class QuoteError(Exception):
    """Live prices could not be fetched."""


class QuoteSource(Protocol):
    """Live last-traded prices for many stocks at once."""

    name: str

    def quotes(self, symbols: list[str]) -> dict[str, Quote]:
        """Prices for the symbols it knows; unknown symbols are left out. Raises QuoteError."""
        ...
