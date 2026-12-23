"""The pre-trade check (AGENTS.md sections 2 and 10): every paper buy passes it first.

Refuses when the kill switch is on, prices are stale, the stock is outside the Nifty 500,
the stop is not below the price, the stock is already held on this horizon, the industry
already has 2 stocks, or the size would break 5% per stock or the paper capital. Size risks
0.5% of capital at the stop, capped by those limits.
"""

import math
from collections.abc import Iterable
from dataclasses import dataclass

from steady.constants import (
    MSG_ALREADY_HELD,
    MSG_BAD_LEVELS,
    MSG_CAPITAL_LIMIT,
    MSG_INDUSTRY_LIMIT,
    MSG_KILL_SWITCH,
    MSG_NOT_IN_UNIVERSE,
    MSG_STALE,
    MSG_STOCK_LIMIT,
    MSG_TOO_SMALL,
    SIGNALS_MAX_PER_INDUSTRY,
    SIGNALS_MAX_STOCK_PCT,
    SIGNALS_RISK_PER_TRADE_PCT,
)
from steady.signals.model import Trade

PCT = 100


@dataclass(frozen=True)
class Order:
    """What the check is asked to allow."""

    symbol: str
    industry: str
    horizon: str
    price: float
    stop: float


@dataclass(frozen=True)
class Market:
    """The state the check needs besides the order."""

    capital: float
    universe: frozenset[str]
    kill_switch: bool
    stale: bool


@dataclass(frozen=True)
class Verdict:
    shares: int
    refused: str | None

    @property
    def allowed(self) -> bool:
        return self.refused is None


def _refuse(reason: str) -> Verdict:
    return Verdict(0, reason)


def check(order: Order, market: Market, open_trades: Iterable[Trade]) -> Verdict:  # noqa: PLR0911 - one exit per rule
    held = list(open_trades)
    if market.kill_switch:
        return _refuse(MSG_KILL_SWITCH)
    if market.stale:
        return _refuse(MSG_STALE)
    if order.symbol not in market.universe:
        return _refuse(MSG_NOT_IN_UNIVERSE)
    if not 0 < order.stop < order.price:
        return _refuse(MSG_BAD_LEVELS)
    if any(t.symbol == order.symbol and t.horizon == order.horizon for t in held):
        return _refuse(MSG_ALREADY_HELD)
    industry_peers = {t.symbol for t in held if t.industry == order.industry} - {order.symbol}
    if len(industry_peers) >= SIGNALS_MAX_PER_INDUSTRY:
        return _refuse(MSG_INDUSTRY_LIMIT)
    in_stock = sum(t.cost_value for t in held if t.symbol == order.symbol)
    stock_room = market.capital * SIGNALS_MAX_STOCK_PCT / PCT - in_stock
    capital_room = market.capital - sum(t.cost_value for t in held)
    by_stock = math.floor(stock_room / order.price)
    by_capital = math.floor(capital_room / order.price)
    by_risk = math.floor(
        market.capital * SIGNALS_RISK_PER_TRADE_PCT / PCT / (order.price - order.stop)
    )
    if by_stock < 1:
        return _refuse(MSG_STOCK_LIMIT)
    if by_capital < 1:
        return _refuse(MSG_CAPITAL_LIMIT)
    if by_risk < 1:
        return _refuse(MSG_TOO_SMALL)
    return Verdict(min(by_stock, by_capital, by_risk), None)
