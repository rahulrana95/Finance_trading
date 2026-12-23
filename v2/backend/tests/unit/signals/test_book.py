"""Paper trades rebuilt from events, and accuracy per horizon."""

from datetime import UTC, datetime, timedelta

from steady.domain import AgentEvent
from steady.signals.book import accuracy, replay, trade_id

AT = datetime(2026, 11, 17, 5, 0, tzinfo=UTC)


def buy(symbol: str, horizon: str = "short", taken: bool = True, at: datetime = AT) -> AgentEvent:
    return AgentEvent(
        at,
        "signal_buy",
        {
            "tradeId": trade_id(symbol, horizon, at),
            "symbol": symbol,
            "industry": "Tech",
            "horizon": horizon,
            "price": 100.0,
            "stop": 90.0,
            "target": 120.0,
            "reasons": ["why"],
            "taken": taken,
            "refused": None if taken else "no",
            "shares": 10 if taken else 0,
            "costs": 2.0,
        },
    )


def sell(event: AgentEvent, price: float, reason: str) -> AgentEvent:
    body = {"tradeId": event.body["tradeId"], "price": price, "reason": reason, "costs": 3.0}
    return AgentEvent(event.at + timedelta(days=2), "signal_exit", body)


def test_replay_keeps_taken_buys_and_closes_them_with_their_exit():
    a, b, refused = buy("A"), buy("B"), buy("C", taken=False)
    trades = {t.symbol: t for t in replay([a, b, refused], [sell(a, 120.0, "target")])}
    assert set(trades) == {"A", "B"}
    assert trades["A"].exit_reason == "target"
    assert trades["A"].costs == 5
    assert trades["A"].profit() == 195
    assert trades["B"].is_open
    assert trade_id("A", "short", AT) == "A:short:2026-11-17T05:00:00+00:00"


def test_accuracy_per_horizon():
    a, b, c = buy("A"), buy("B"), buy("C")
    trades = replay([a, b, c, buy("D", "long")], [sell(a, 120.0, "target"), sell(b, 90.0, "stop")])
    stats = accuracy(trades)
    short = stats["short"]
    assert (short["open"], short["closed"], short["winRatePct"]) == (1, 2, 50.0)
    assert short["exitReasons"] == {"target": 1, "stop": 1}
    assert short["profitRupees"] == 195 + -105
    assert short["avgReturnPct"] == round((19.5 - 10.5) / 2, 2)
    assert short["avgR"] == round((195 / 100 - 105 / 100) / 2, 2)
    assert stats["long"] == {
        "open": 1,
        "closed": 0,
        "winRatePct": None,
        "avgReturnPct": None,
        "avgR": None,
        "profitRupees": 0,
        "exitReasons": {},
    }
    assert stats["medium"]["closed"] == 0
