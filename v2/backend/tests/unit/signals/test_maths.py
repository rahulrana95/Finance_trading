"""Indicators, delivery costs and the trade model."""

from dataclasses import replace
from datetime import UTC, datetime
from typing import Any

import pytest

from steady.signals.costs import order_costs
from steady.signals.indicators import atr, ema, pct_change, rsi, sma
from steady.signals.model import Trade

AT = datetime(2026, 11, 17, tzinfo=UTC)


def test_averages_follow_the_series():
    assert ema([10.0, 10.0, 10.0], 3) == 10
    assert ema([10.0, 20.0], 3) == pytest.approx(15)
    assert sma([1.0, 2.0, 3.0, 4.0], 2) == 3.5


def test_rsi_extremes_and_middle():
    assert rsi([5.0, 5.0, 5.0], 14) == 50
    assert rsi([1.0, 2.0, 3.0], 14) == 100
    assert rsi([3.0, 2.0, 1.0], 14) == 0
    assert 0 < rsi([1.0, 3.0, 2.0], 14) < 100


def test_atr_uses_the_true_range_across_gaps():
    # second bar gaps up: the true range is from the previous close, not the bar's own range
    assert atr([2.0, 12.0], [1.0, 11.0], [1.5, 11.5], 1) == pytest.approx(10.5)


def test_pct_change():
    assert pct_change(100, 110) == pytest.approx(10)


def test_delivery_costs_buy_has_stamp_sell_has_depository_charge():
    buy, sell = order_costs(100_000, buy=True), order_costs(100_000, buy=False)
    # STT 100 + stamp 15 + brokerage/fees with GST
    assert buy == pytest.approx(100 + 15 + (20 + 2.97 + 0.1) * 1.18, rel=1e-6)
    assert sell == pytest.approx(100 + (20 + 2.97 + 0.1 + 15.34) * 1.18, rel=1e-6)


BASE = Trade("A:short:x", "A", "Tech", "short", AT, 100.0, 10, 95.0, 110.0, ("r",))


def make_trade(**kw: Any) -> Trade:
    return replace(BASE, **kw)


def test_trade_profit_open_closed_and_r():
    t = make_trade(costs=4.0)
    assert t.is_open
    assert t.opened_on == AT.date()
    assert t.cost_value == 1000
    assert t.profit() == 0
    assert t.profit(105) == 46
    closed = make_trade(closed_at=AT, exit_price=110.0, costs=10.0)
    assert not closed.is_open
    assert closed.profit(1) == 90  # a closed trade ignores later prices
    assert closed.r_multiple() == pytest.approx(90 / 50)
    assert make_trade(stop=100.0, exit_price=101.0).r_multiple() == 0
