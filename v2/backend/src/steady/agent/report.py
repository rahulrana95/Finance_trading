"""Turns one replay of the paper agent into the snapshot the dashboard shows (plain JSON).

Money is sent as text rupees (2 decimals) so nothing is rounded twice; the interface formats.
"""

from collections.abc import Mapping, Sequence
from datetime import date
from decimal import Decimal
from typing import Any

from fintrade.backtest.data import DayBars
from fintrade.backtest.engine import BacktestResult
from fintrade.backtest.metrics import compute_metrics
from fintrade.backtest.trades import ClosedTrade, OpenTrade, mark_pnl
from fintrade.core.bars import OptionType
from fintrade.core.instruments import Position, Side
from fintrade.core.limits import HARD_LIMITS
from fintrade.core.risk.budget import budget_status
from fintrade.core.rules.strategy_config import DEFAULT_EXIT

from steady.agent.conviction import Market, Scored
from steady.agent.policy import DayNote

PCT = Decimal(100)
ZERO = Decimal(0)
TOP_CANDIDATES = 9


def money(value: Decimal) -> str:
    return f"{value:.2f}"


def legs(position: Position) -> list[dict[str, Any]]:
    """Hedges first: the order they are opened in (AGENTS.md section 2)."""
    ordered = sorted(position.legs, key=lambda leg: leg.side is Side.SELL)
    return [
        {
            "side": leg.side.value,
            "strike": f"{leg.contract.strike:.0f}",
            "type": str(leg.contract.option_type),
            "lots": leg.lots,
        }
        for leg in ordered
    ]


def label(position: Position) -> str:
    shorts = sorted(f"{leg.contract.strike:.0f}" for leg in position.legs if leg.side is Side.SELL)
    longs = sorted(f"{leg.contract.strike:.0f}" for leg in position.legs if leg.side is Side.BUY)
    return f"{' / '.join(shorts)} sold, {' / '.join(longs)} bought"


def scored_out(s: Scored, *, parts: bool) -> dict[str, Any]:
    out: dict[str, Any] = {
        "structure": str(s.candidate.structure),
        "label": label(s.candidate.position),
        "width": f"{s.candidate.width:.0f}",
        "shortDelta": f"{max(s.candidate.short_deltas.values()):.3f}",
        "score": s.score,
        "credit": money(s.credit),
        "maxLoss": money(s.max_loss),
    }
    if parts:
        out["parts"] = [
            {"name": p.name, "points": round(p.points, 1), "most": p.most, "detail": p.detail}
            for p in s.parts
        ]
    return out


def chosen_for(notes: Mapping[date, DayNote], trade: OpenTrade) -> Scored | None:
    note = notes.get(trade.entry_day)
    if note and note.chosen and note.chosen.candidate.position == trade.position:
        return note.chosen
    return None


def credit_per_unit(trade: OpenTrade) -> Decimal:
    prices = trade.entry_prices
    return (
        sum(
            (prices[leg.contract] if leg.side is Side.SELL else -prices[leg.contract])
            for leg in trade.position.legs
        )
        or ZERO
    )


def open_out(trade: OpenTrade, bars: DayBars, notes: Mapping[date, DayNote]) -> dict[str, Any]:
    chosen = chosen_for(notes, trade)
    now = sum(
        (bars[leg.contract].mark if leg.side is Side.SELL else -bars[leg.contract].mark)
        for leg in trade.position.legs
    )
    credit = credit_per_unit(trade)
    return {
        "id": trade.trade_id,
        "structure": str(trade.position.structure),
        "label": label(trade.position),
        "legs": legs(trade.position),
        "expiry": trade.position.expiry.isoformat(),
        "opened": trade.entry_day.isoformat(),
        "lotSize": trade.lot_size,
        "credit": money(credit),
        "now": money(Decimal(now)),
        "unrealised": money(mark_pnl(trade, bars) - trade.entry_costs),
        "maxProfit": money(trade.max_profit),
        "maxLoss": money(trade.max_loss),
        "margin": money(trade.margin),
        "stopAt": money(credit * (1 + DEFAULT_EXIT.stop_loss_multiple_of_credit)),
        "targetAt": money(credit * (1 - DEFAULT_EXIT.profit_target_pct_of_max / PCT)),
        "conviction": scored_out(chosen, parts=True) if chosen else None,
    }


def closed_out(closed: ClosedTrade, notes: Mapping[date, DayNote]) -> dict[str, Any]:
    chosen = chosen_for(notes, closed.trade)
    return {
        "id": closed.trade.trade_id,
        "structure": str(closed.trade.position.structure),
        "label": label(closed.trade.position),
        "opened": closed.trade.entry_day.isoformat(),
        "closed": closed.exit_day.isoformat(),
        "reasons": list(closed.reasons),
        "costs": money(closed.trade.entry_costs + closed.exit_costs),
        "net": money(closed.net_pnl),
        "conviction": chosen.score if chosen else None,
    }


def market_out(market: Market | None) -> dict[str, Any] | None:
    if market is None:
        return None
    same = [(c, b) for c, b in market.bars.items() if c.expiry == market.expiry and b.open_interest]
    puts = [(c, b) for c, b in same if c.option_type is OptionType.PUT]
    calls = [(c, b) for c, b in same if c.option_type is OptionType.CALL]
    put_oi = sum(b.open_interest for _, b in puts)
    call_oi = sum(b.open_interest for _, b in calls)
    return {
        "day": market.day.isoformat(),
        "expiry": market.expiry.isoformat(),
        "forward": round(market.forward, 2),
        "atmIv": round(market.atm_iv, 4),
        "expectedMovePct": round(market.expected_move / market.forward, 4),
        "putWall": f"{max(puts, key=lambda x: x[1].open_interest)[0].strike:.0f}" if puts else None,
        "callWall": f"{max(calls, key=lambda x: x[1].open_interest)[0].strike:.0f}"
        if calls
        else None,
        "putCallRatio": round(put_oi / call_oi, 2) if call_oi else None,
    }


def decisions_out(result: BacktestResult, notes: Mapping[date, DayNote]) -> list[dict[str, Any]]:
    out = []
    for decision in reversed(result.decisions):
        note = notes.get(decision.day, DayNote())
        out.append(
            {
                "day": decision.day.isoformat(),
                "kind": str(decision.kind),
                "details": list(decision.details),
                "reason": note.reason,
                "masked": note.masked,
                "chosen": scored_out(note.chosen, parts=True) if note.chosen else None,
                "candidates": [scored_out(s, parts=False) for s in note.scored[:TOP_CANDIDATES]],
            }
        )
    return out


def account_out(
    capital: Decimal, result: BacktestResult, open_trades: Sequence[OpenTrade]
) -> dict[str, Any]:
    daily = result.daily
    last = daily[-1] if daily else None
    status = budget_status(capital, daily) if daily else None
    metrics = compute_metrics(capital, daily, result.closed) if daily else None
    realised = last.realized_total if last else ZERO
    unrealised = last.open_mtm if last else ZERO
    return {
        "capital": money(capital),
        "equity": money(capital + realised + unrealised),
        "realised": money(realised),
        "unrealised": money(unrealised),
        "openMaxLoss": money(sum((t.max_loss for t in open_trades), start=ZERO)),
        "weekLoss": money(max(-status.week_pnl, ZERO)) if status else "0.00",
        "weekLimit": money(capital * HARD_LIMITS.max_weekly_loss_pct / PCT),
        "monthDrawdown": money(status.month_drawdown) if status else "0.00",
        "monthLimit": money(capital * HARD_LIMITS.max_monthly_drawdown_pct / PCT),
        "remainingBudget": money(status.remaining_monthly_budget)
        if status
        else money(capital * HARD_LIMITS.max_monthly_drawdown_pct / PCT),
        "limitHit": bool(status and status.any_limit_hit),
        "marginUsed": money(sum((t.margin for t in open_trades), start=ZERO)),
        "marginLimit": money(capital * HARD_LIMITS.max_margin_used_pct / PCT),
        "maxDrawdownPct": f"{metrics.max_drawdown_pct:.2f}" if metrics else "0.00",
        "worstWeek": money(metrics.worst_week.pnl) if metrics else "0.00",
        "worstMonth": money(metrics.worst_month.pnl) if metrics else "0.00",
        "trades": metrics.trades if metrics else 0,
        "wins": metrics.wins if metrics else 0,
        "daily": [{"day": d.day.isoformat(), "equity": money(capital + d.equity)} for d in daily],
    }
