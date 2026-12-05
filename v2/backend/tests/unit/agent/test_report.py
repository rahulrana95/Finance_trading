"""The snapshot helpers on their own: missing notes and missing markets."""

from datetime import date
from decimal import Decimal

from fintrade.backtest.fills import BarFillModel, FillConfig, ProportionalSpread
from fintrade.backtest.trades import OpenTrade, Ticket, close_trade, open_trade
from fintrade.core.bars import OptionType

from steady.agent.conviction import Market
from steady.agent.policy import ConvictionEntry, DayNote
from steady.agent.report import closed_out, label, market_out, money, open_out
from tests.chain import chain, day_bars

DAY, EXPIRY = date(2026, 12, 7), date(2026, 12, 15)
FILLS = BarFillModel(FillConfig(), ProportionalSpread())
BARS = day_bars(chain(DAY, EXPIRY, vol=0.13))


def a_trade() -> tuple[OpenTrade, ConvictionEntry]:
    agent = ConvictionEntry(Decimal(500_000), lambda day: False, FILLS)
    proposal = agent.propose(DAY, BARS, EXPIRY)
    assert proposal is not None
    return open_trade(Ticket(7, proposal.position, 65, Decimal(1)), DAY, BARS, FILLS), agent


def test_a_trade_without_a_matching_note_has_no_conviction():
    trade, agent = a_trade()
    assert open_out(trade, BARS, {})["conviction"] is None
    other = {DAY: DayNote()}  # a note that chose nothing
    closed = close_trade(trade, DAY, BARS, FILLS, ["profit_target"])
    assert closed_out(closed, other)["conviction"] is None
    chosen = agent.notes[DAY].chosen
    assert chosen is not None
    assert closed_out(closed, agent.notes)["conviction"] == chosen.score
    out = open_out(trade, BARS, agent.notes)
    assert (out["id"], out["lotSize"], out["margin"]) == (7, 65, "1.00")
    assert out["label"] == label(trade.position)


def test_market_summary_without_a_market_or_one_side():
    assert market_out(None) is None
    calls = {c: b for c, b in BARS.items() if c.option_type is OptionType.CALL}
    out = market_out(Market(DAY, EXPIRY, 25_000.0, 0.13, 8 / 365, calls))
    assert out is not None
    assert (out["putWall"], out["putCallRatio"]) == (None, 0.0)
    puts = {c: b for c, b in BARS.items() if c.option_type is OptionType.PUT}
    out = market_out(Market(DAY, EXPIRY, 25_000.0, 0.13, 8 / 365, puts))
    assert out is not None
    assert (out["callWall"], out["putCallRatio"]) == (None, None)
    assert money(Decimal("1.005")) == "1.00"
