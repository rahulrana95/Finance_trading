"""The agent's entry choice (masks, conviction, kill switch) and its daily exit."""

from dataclasses import replace
from datetime import date, timedelta
from decimal import Decimal

import pytest
from fintrade.backtest.candidates import generate_candidates
from fintrade.backtest.fills import BarFillModel, FillConfig, ProportionalSpread
from fintrade.backtest.trades import Ticket, open_trade
from fintrade.core.calendar import ExpiryCalendar, TradingCalendar

from steady.agent import policy
from steady.agent.conviction import market_of, score
from steady.agent.policy import (
    CANDIDATES,
    NO_EDGE,
    OVER_BUDGET,
    OVER_MARGIN,
    ConvictionEntry,
    DailyExit,
    margin_estimate,
    next_weekday,
    priced,
)
from steady.constants import DAILY_TIME_EXIT
from tests.chain import chain, day_bars

DAY, EXPIRY = date(2026, 12, 7), date(2026, 12, 15)
FILLS = BarFillModel(FillConfig(), ProportionalSpread())
CALM = day_bars(chain(DAY, EXPIRY, vol=0.13))


def entry(capital: int = 500_000, off: bool = False) -> ConvictionEntry:
    return ConvictionEntry(Decimal(capital), lambda day: off, FILLS)


def test_proposes_the_highest_conviction_trade_that_passes_every_mask():
    agent = entry()
    proposal = agent.propose(DAY, CALM, EXPIRY)
    assert proposal is not None
    note = agent.notes[DAY]
    assert note.chosen is not None
    assert proposal.position == note.chosen.candidate.position
    assert note.reason.startswith(f"chose conviction {note.chosen.score}, profit at target ₹")
    assert note.masked[NO_EDGE] > 0  # the 50-point spreads do not cover their costs
    assert [s.score for s in note.scored] == sorted((s.score for s in note.scored), reverse=True)
    assert proposal.margin_required > 0


def test_small_capital_masks_everything_over_the_loss_budget():
    agent = entry(capital=100_000)
    assert agent.propose(DAY, CALM, EXPIRY) is None
    note = agent.notes[DAY]
    assert note.masked[OVER_BUDGET] > 0
    assert note.reason.startswith("every candidate was masked: ")
    assert OVER_BUDGET in note.reason


def test_rich_volatility_leaves_no_edge_after_costs():
    agent = entry()
    assert agent.propose(DAY, day_bars(chain(DAY, EXPIRY, vol=0.30)), EXPIRY) is None
    assert set(agent.notes[DAY].masked) == {NO_EDGE}


def test_below_the_conviction_bar_nothing_is_proposed(monkeypatch: pytest.MonkeyPatch):
    monkeypatch.setattr(policy, "MIN_CONVICTION", 99)
    agent = entry()
    assert agent.propose(DAY, CALM, EXPIRY) is None
    assert "is below 99" in agent.notes[DAY].reason


def test_kill_switch_no_prices_and_thin_markets():
    agent = entry(off=True)
    assert agent.propose(DAY, CALM, EXPIRY) is None
    assert agent.notes[DAY].reason == "kill switch on: no new trades"
    agent = entry()
    assert agent.propose(DAY, {}, EXPIRY) is None
    assert agent.notes[DAY].reason == f"no usable prices for the {EXPIRY} expiry"
    thin = day_bars(chain(DAY, EXPIRY, vol=0.13, contracts=10))
    assert agent.propose(DAY, thin, EXPIRY) is None
    assert agent.notes[DAY].reason == "no candidate passed the liquidity and price checks"


def test_each_mask_in_order():
    agent = entry(capital=1_000_000)
    market = market_of(DAY, CALM, EXPIRY)
    assert market is not None
    candidate = generate_candidates(DAY, CALM, EXPIRY, CANDIDATES)[1]
    good = priced(score(candidate, market), DAY, CALM, FILLS)
    assert agent._mask(good) is None
    assert agent._mask(replace(good, margin=Decimal(600_001))) == OVER_MARGIN
    assert agent._mask(replace(good, edge=Decimal(0))) == NO_EDGE
    huge = replace(good, trade=replace(good.trade, max_loss=Decimal(30_001)))
    assert agent._mask(huge) == OVER_BUDGET


def test_margin_counts_only_the_biggest_short_leg():
    market = market_of(DAY, CALM, EXPIRY)
    assert market is not None
    condor = next(
        c
        for c in generate_candidates(DAY, CALM, EXPIRY, CANDIDATES)
        if str(c.structure) == "iron_condor"
    )
    trade = open_trade(Ticket(0, condor.position, 65, Decimal(0)), DAY, CALM, FILLS)
    biggest = max(leg.contract.strike for leg in condor.position.legs if str(leg.side) == "sell")
    assert margin_estimate(trade) == biggest * 65 * 2 / 100 + trade.max_loss


def test_next_weekday_skips_the_weekend():
    assert next_weekday(date(2026, 12, 7)) == date(2026, 12, 8)
    assert next_weekday(date(2026, 12, 11)) == date(2026, 12, 14)


def test_the_daily_exit_closes_on_the_last_run_before_the_deadline():
    days = [DAY + timedelta(days=i) for i in range(9) if (DAY + timedelta(days=i)).weekday() < 5]
    calendar = ExpiryCalendar([EXPIRY], TradingCalendar(days))
    agent = entry()
    proposal = agent.propose(DAY, CALM, EXPIRY)
    assert proposal is not None
    trade = open_trade(Ticket(1, proposal.position, 65, Decimal(0)), DAY, CALM, FILLS)
    exits = DailyExit(calendar)
    tuesday = date(2026, 12, 8)
    same = day_bars(chain(tuesday, EXPIRY, vol=0.13))
    assert exits.reasons(trade, tuesday, same, loss_limit_hit=False) == []
    assert exits.reasons(trade, tuesday, same, loss_limit_hit=True) != []
    friday = date(2026, 12, 11)
    later = day_bars(chain(friday, EXPIRY, vol=0.17))
    found = exits.reasons(trade, friday, later, loss_limit_hit=False)
    assert found == [DAILY_TIME_EXIT]
