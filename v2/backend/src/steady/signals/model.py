"""The signal engine's data: quotes, setups, paper trades and their results."""

from dataclasses import dataclass
from datetime import date, datetime


@dataclass(frozen=True)
class Quote:
    symbol: str
    price: float
    at: datetime  # when the price was fetched


@dataclass(frozen=True)
class Setup:
    """A rule's buy recommendation for one stock and horizon."""

    horizon: str
    stop: float
    target: float
    reasons: tuple[str, ...]


@dataclass(frozen=True)
class Trade:
    """A paper trade: opened on a buy recommendation, closed by stop, target, time or an
    exit signal."""

    trade_id: str
    symbol: str
    industry: str
    horizon: str
    opened_at: datetime
    entry: float
    shares: int
    stop: float
    target: float
    reasons: tuple[str, ...]
    closed_at: datetime | None = None
    exit_price: float | None = None
    exit_reason: str | None = None
    costs: float = 0.0

    @property
    def is_open(self) -> bool:
        return self.closed_at is None

    @property
    def opened_on(self) -> date:
        return self.opened_at.date()

    @property
    def cost_value(self) -> float:
        return self.entry * self.shares

    def profit(self, price: float | None = None) -> float:
        """Rupees after costs: realised if closed, else at `price` (before exit costs)."""
        last = self.exit_price if self.exit_price is not None else price
        if last is None:
            return 0.0
        return (last - self.entry) * self.shares - self.costs

    def r_multiple(self) -> float:
        """Profit in units of the risk taken at entry (entry minus stop)."""
        risk = (self.entry - self.stop) * self.shares
        return self.profit() / risk if risk > 0 else 0.0
