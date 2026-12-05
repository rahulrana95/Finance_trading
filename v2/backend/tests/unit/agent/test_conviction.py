"""Conviction: each part of the 0-100 score, from a synthetic chain."""

from datetime import date
from decimal import Decimal

import pytest
from fintrade.backtest.candidates import generate_candidates
from fintrade.core.bars import OptionType

from steady.agent.conviction import Market, clamp, lakh, market_of, score
from steady.agent.policy import CANDIDATES
from tests.chain import bar, chain, day_bars

DAY, EXPIRY = date(2026, 12, 7), date(2026, 12, 15)


def market(**knobs) -> Market:
    found = market_of(DAY, day_bars(chain(DAY, EXPIRY, vol=0.13, **knobs)), EXPIRY)
    assert found is not None
    return found


def first(found: Market, structure: str = "bull_put"):
    candidates = generate_candidates(DAY, found.bars, EXPIRY, CANDIDATES)
    return next(c for c in candidates if str(c.structure) == structure)


def parts(found: Market, structure: str = "bull_put") -> dict[str, float]:
    return {p.name: p.points for p in score(first(found, structure), found).parts}


def test_the_market_reads_forward_iv_and_expected_move():
    found = market()
    assert found.forward == pytest.approx(25_000, abs=1)
    assert found.atm_iv == pytest.approx(0.13, abs=0.001)
    assert found.expected_move == pytest.approx(25_000 * 0.13 * (8 / 365) ** 0.5, rel=0.01)


def test_no_market_without_a_usable_chain():
    assert market_of(DAY, {}, EXPIRY) is None
    tiny = [
        bar(DAY, EXPIRY, kind, strike, Decimal("0.01"))
        for strike in (24_950, 25_000, 25_050)
        for kind in (OptionType.CALL, OptionType.PUT)
    ]
    assert market_of(DAY, day_bars(tiny), EXPIRY) is None


def test_the_score_adds_six_parts_and_keeps_the_lot_and_credit():
    found = market()
    candidate = first(found)
    scored = score(candidate, found)
    assert [p.name for p in scored.parts] == [
        "Beyond the expected move",
        "Open interest wall",
        "Change in open interest",
        "Credit for the risk",
        "Liquidity",
        "Delta",
    ]
    assert scored.score == round(sum(p.points for p in scored.parts))
    assert 0 <= scored.score <= 100
    assert scored.lot_size == 65
    assert scored.credit > 0
    assert scored.max_loss == (candidate.width - scored.credit) * 65 * candidate.position.lots
    assert all(0 <= p.points <= p.most for p in scored.parts)


def test_an_oi_wall_beyond_the_short_strike_scores_nothing_and_inside_scores_fully():
    found = market()
    short = next(leg for leg in first(found).position.legs if str(leg.side) == "sell")
    inside = int(short.contract.strike) + 100

    def wall_at(strike: int):
        return lambda kind, k: 9_000_000 if k == strike and kind is OptionType.PUT else 100_000

    assert parts(market(oi=wall_at(inside)))["Open interest wall"] == pytest.approx(20)
    beyond = parts(market(oi=wall_at(int(short.contract.strike) - 500)))["Open interest wall"]
    assert beyond == pytest.approx(20 * 100_000 / 9_000_000)


def test_no_open_interest_at_all_scores_no_wall():
    found = market(oi=lambda kind, k: 0)
    scored = score(first(found), found)
    wall = next(p for p in scored.parts if p.name == "Open interest wall")
    assert wall.points == 0
    assert "No put open interest" in wall.detail


def test_new_writing_between_strike_and_forward_scores_the_change_part():
    found = market()
    short = int(
        next(leg for leg in first(found).position.legs if str(leg.side) == "sell").contract.strike
    )

    def added(kind, k):
        return 50_000 if kind is OptionType.PUT and short <= k < 25_000 else 0

    assert parts(market(change=added))["Change in open interest"] == pytest.approx(15)
    cut = parts(market(change=lambda kind, k: -50_000))["Change in open interest"]
    assert cut == 0
    assert parts(market())["Change in open interest"] == 0  # nothing changed


def test_thin_trading_and_both_sides_of_a_condor():
    thin = market(contracts=2_000)
    assert parts(thin)["Liquidity"] == pytest.approx(10 * 2_000 / 20_000)
    condor = score(first(market(), "iron_condor"), market())
    assert "put" in condor.parts[1].detail
    assert "call" in condor.parts[1].detail


def test_helpers():
    assert (clamp(-1), clamp(0.5), clamp(2)) == (0.0, 0.5, 1.0)
    assert lakh(650_000) == "6.5 L"
