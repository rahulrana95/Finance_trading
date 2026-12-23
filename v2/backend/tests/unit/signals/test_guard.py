"""The pre-trade check: every refusal, and sizing by risk, stock cap and capital."""

import pytest

from steady.signals.guard import Market, Order, check
from tests.unit.signals.test_maths import make_trade

CAPITAL = 2_000_000.0
MARKET = Market(CAPITAL, frozenset({"A", "B", "C", "D"}), kill_switch=False, stale=False)
ORDER = Order("A", "Tech", "short", 100.0, 90.0)


def test_size_risks_half_a_percent_capped_at_five_percent_of_capital():
    verdict = check(ORDER, MARKET, [])
    # risk 10,000 / 10 a share = 1,000 shares; 5% cap = 100,000 / 100 = 1,000 shares
    assert (verdict.allowed, verdict.shares) == (True, 1000)
    wide = check(Order("A", "Tech", "short", 100.0, 99.0), MARKET, [])
    assert wide.shares == 1000  # risk allows 10,000; the 5% cap wins


@pytest.mark.parametrize(
    ("market", "order", "held", "reason"),
    [
        (Market(CAPITAL, MARKET.universe, True, False), ORDER, [], "Kill switch on: no new trades"),
        (
            Market(CAPITAL, MARKET.universe, False, True),
            ORDER,
            [],
            "Prices older than 5 minutes: no new trades",
        ),
        (MARKET, Order("Z", "Tech", "short", 100.0, 90.0), [], "Not in the Nifty 500"),
        (MARKET, Order("A", "Tech", "short", 100.0, 100.0), [], "Stop is not below the price"),
        (MARKET, Order("A", "Tech", "short", 100.0, 0.0), [], "Stop is not below the price"),
        (MARKET, ORDER, [make_trade()], "Already held on this horizon"),
        (
            MARKET,
            ORDER,
            [make_trade(symbol="B"), make_trade(symbol="C")],
            "Already 2 stocks in this industry",
        ),
        (
            MARKET,
            ORDER,
            [make_trade(horizon="long", entry=100_000.0, shares=1)],
            "Would exceed 5% of capital in one stock",
        ),
        (
            MARKET,
            ORDER,
            [make_trade(symbol="D", industry="Bank", entry=2_000_000.0, shares=1)],
            "Not enough paper capital left",
        ),
        (
            Market(100.0, MARKET.universe, False, False),
            Order("A", "Tech", "short", 1.0, 0.1),
            [],
            "Position would be under one share",
        ),
    ],
)
def test_refusals(market, order, held, reason):
    verdict = check(order, market, held)
    assert (verdict.allowed, verdict.shares, verdict.refused) == (False, 0, reason)


def test_same_stock_other_industry_peer_and_other_horizon_are_allowed():
    held = [make_trade(symbol="A", horizon="long", entry=10.0, shares=1), make_trade(symbol="B")]
    assert check(ORDER, MARKET, held).allowed
