from datetime import timedelta

from koshava.algos import BY_ID
from koshava.constants import Action, Freshness, OptionType, Side
from koshava.decisions import DecisionService, Leg, StockPick, failed, normalize
from tests.support.fakes import T0, Clock, FakeSignals, enter, no_entry

TR = BY_ID["trend-rider"]


def test_no_entry_keeps_reasons_watch_and_planned_legs_hedge_first():
    d = normalize(no_entry(), T0)
    assert d.action is Action.NO_ENTRY
    assert d.freshness is Freshness.FRESH
    assert d.legs == (Leg(Side.BUY, 24850, OptionType.PUT), Leg(Side.SELL, 25050, OptionType.PUT))
    assert d.watch
    assert d.reasons
    j = d.to_json()
    assert j["action"] == "no_entry"
    assert j["legs"][0] == {"side": "buy", "strike": 24850, "option": "PE"}
    assert j["checkedAt"] == T0.isoformat()
    assert j["daysToExpiry"] == 7


def test_enter_is_recognised():
    assert normalize(enter(), T0).action is Action.ENTER


def test_call_side_legs():
    d = normalize(enter(side="CALL", short=26000, hedge=26200), T0)
    assert d.legs[1] == Leg(Side.SELL, 26000, OptionType.CALL)


def test_stale_data_can_never_enter():
    d = normalize(enter(reasons=["data is STALE: last bar 2026-12-18"]), T0)
    assert d.action is Action.NO_ENTRY
    assert d.freshness is Freshness.STALE


def test_plan_lines_are_parsed_for_algos_without_short_and_hedge():
    raw = {
        "action": "NO ENTRY",
        "legs": ["nothing here", "Plan:  SELL 25450 PE, BUY 25250 PE (1%)"],
    }
    assert normalize(raw, T0).legs == (
        Leg(Side.BUY, 25250, OptionType.PUT),
        Leg(Side.SELL, 25450, OptionType.PUT),
    )


def test_stock_list_and_next_check_are_kept():
    raw = {
        "action": "ENTER",
        "kind": "stocks",
        "stocks": [
            {
                "symbol": "TITAN",
                "industry": "Consumer Durables",
                "rank": 1,
                "momentumPct": 41.234,
                "price": 3501.255,
                "shares": 14,
                "held": False,
            }
        ],
        "next_rebalance": "2026-12-31",
    }
    d = normalize(raw, T0)
    assert d.action is Action.ENTER
    assert d.legs == ()
    assert d.stocks == (StockPick("TITAN", "Consumer Durables", 1, 41.2, 3501.26, 14),)
    j = d.to_json()
    assert j["stocks"][0] == {
        "symbol": "TITAN",
        "industry": "Consumer Durables",
        "rank": 1,
        "momentumPct": 41.2,
        "price": 3501.26,
        "shares": 14,
    }
    assert j["nextCheck"] == "2026-12-31"


def test_empty_answer_is_a_safe_no_entry():
    d = normalize({}, T0)
    assert d.action is Action.NO_ENTRY
    assert d.legs == ()
    assert d.close is None
    assert d.expiry is None
    assert d.days_to_expiry is None
    assert d.day is None
    assert d.stocks == ()
    assert d.to_json()["nextCheck"] is None


def test_failed_is_an_error_and_stale():
    d = failed("RuntimeError", T0)
    assert d.action is Action.ERROR
    assert d.freshness is Freshness.STALE
    assert "No answer means no entry" in d.reasons[0]


def service(signals, clock, ttl=timedelta(minutes=5)):
    return DecisionService(source=signals, clock=clock, ttl=ttl)


def test_cached_within_ttl_and_refreshed_after():
    sig, clock = FakeSignals(), Clock()
    svc = service(sig, clock)
    first = svc.today(TR)
    clock.advance(timedelta(minutes=4, seconds=59))
    assert svc.today(TR) is first
    assert sig.calls == ["trend-rider"]
    assert sig.refreshes == 1
    clock.advance(timedelta(seconds=1))
    assert svc.today(TR) is not first
    assert sig.refreshes == 2


def test_one_download_serves_every_algo_in_the_window():
    sig = FakeSignals()
    svc = service(sig, Clock())
    svc.warm()
    assert sig.refreshes == 1
    assert len(sig.calls) == 6


def test_download_failure_still_decides_on_cached_data():
    sig = FakeSignals(refresh_fails=True)
    d = service(sig, Clock()).today(TR)
    assert d.action is Action.NO_ENTRY


def test_broken_algo_gives_error_not_a_crash():
    sig = FakeSignals(fail={"trend-rider"})
    d = service(sig, Clock()).today(TR)
    assert d.action is Action.ERROR
