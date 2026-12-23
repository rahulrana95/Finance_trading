"""Paper trades rebuilt from the append-only events, and their accuracy."""

from collections.abc import Iterable
from dataclasses import replace
from datetime import datetime
from typing import Any

from steady.constants import HORIZON_MAX_DAYS
from steady.domain import AgentEvent
from steady.signals.model import Trade


def trade_from(event: AgentEvent) -> Trade:
    b = event.body
    return Trade(
        trade_id=b["tradeId"],
        symbol=b["symbol"],
        industry=b["industry"],
        horizon=b["horizon"],
        opened_at=event.at,
        entry=b["price"],
        shares=b["shares"],
        stop=b["stop"],
        target=b["target"],
        reasons=tuple(b["reasons"]),
        costs=b["costs"],
    )


def replay(buys: Iterable[AgentEvent], exits: Iterable[AgentEvent]) -> list[Trade]:
    """Every taken buy as a trade, closed where an exit event names it."""
    trades = {e.body["tradeId"]: trade_from(e) for e in buys if e.body["taken"]}
    for e in exits:
        t = trades[e.body["tradeId"]]
        trades[t.trade_id] = replace(
            t,
            closed_at=e.at,
            exit_price=e.body["price"],
            exit_reason=e.body["reason"],
            costs=t.costs + e.body["costs"],
        )
    return list(trades.values())


def trade_id(symbol: str, horizon: str, at: datetime) -> str:
    return f"{symbol}:{horizon}:{at.isoformat()}"


def accuracy(trades: Iterable[Trade]) -> dict[str, dict[str, Any]]:
    """Per horizon: closed trades, win rate, average return and R, profit, exit reasons."""
    out: dict[str, dict[str, Any]] = {}
    all_trades = list(trades)
    for horizon in HORIZON_MAX_DAYS:
        mine = [t for t in all_trades if t.horizon == horizon]
        closed = [t for t in mine if not t.is_open]
        wins = [t for t in closed if t.profit() > 0]
        reasons: dict[str, int] = {}
        for t in closed:
            reasons[str(t.exit_reason)] = reasons.get(str(t.exit_reason), 0) + 1
        out[horizon] = {
            "open": len(mine) - len(closed),
            "closed": len(closed),
            "winRatePct": round(100 * len(wins) / len(closed), 1) if closed else None,
            "avgReturnPct": (
                round(sum(100 * t.profit() / t.cost_value for t in closed) / len(closed), 2)
                if closed
                else None
            ),
            "avgR": round(sum(t.r_multiple() for t in closed) / len(closed), 2) if closed else None,
            "profitRupees": round(sum(t.profit() for t in closed), 2),
            "exitReasons": reasons,
        }
    return out
