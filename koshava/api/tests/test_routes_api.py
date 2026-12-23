from datetime import UTC, datetime

from koshava.algos import ALGOS
from tests.support.fakes import (
    Clock,
    FakeSignals,
    client,
    enter,
    settings,
    signed_in,
    write_results,
)


def test_algo_routes_need_sign_in():
    c = client(settings())
    assert c.get("/api/algos").status_code == 401
    assert c.get("/api/algos/trend-rider").status_code == 401


def test_public_routes():
    c = client(settings())
    assert c.get("/api/health").json() == {"status": "ok"}
    assert c.get("/api/config").json() == {
        "googleClientId": settings().google_client_id,
        "mode": "paper",
    }


def test_list_has_every_algo_with_today(tmp_path):
    write_results(tmp_path, ALGOS[0].folder)
    sig = FakeSignals(answers={"trend-rider": enter()})
    body = signed_in(client(settings(tmp_path), sig)).get("/api/algos").json()
    assert body["market"] == "open"
    assert body["mode"] == "paper"
    assert [a["id"] for a in body["algos"]] == [a.id for a in ALGOS]
    tr = body["algos"][0]
    assert tr["today"]["action"] == "enter"
    assert tr["hasBacktest"] is True
    assert tr["summary"] == "backtest +21.8% a year"
    assert tr["stage"] == "paper_candidate"
    assert tr["walkForwardPct"] == 7.6
    assert body["algos"][1]["walkForwardPct"] is None
    assert body["algos"][3]["summary"] == "no backtest yet"
    assert tr["kind"] == "options"
    mr = body["algos"][-1]
    assert (mr["id"], mr["kind"]) == ("momentum-rider", "stocks")
    assert mr["summary"].startswith("backtest +13.1% a year")
    assert mr["hasBacktest"] is False


def test_market_closed_at_night(tmp_path):
    night = Clock(datetime(2026, 12, 22, 18, 0, tzinfo=UTC))
    body = signed_in(client(settings(tmp_path), clock=night)).get("/api/algos").json()
    assert body["market"] == "closed"


def test_one_algo_in_full(tmp_path):
    write_results(tmp_path, ALGOS[0].folder)
    body = signed_in(client(settings(tmp_path))).get("/api/algos/trend-rider").json()
    assert body["rules"]
    assert body["results"]["summary"]["trades"] == 54
    assert body["today"]["legs"][0]["side"] == "buy"


def test_unknown_algo_is_404(tmp_path):
    assert signed_in(client(settings(tmp_path))).get("/api/algos/nope").status_code == 404


def test_one_broken_algo_does_not_break_the_list(tmp_path):
    sig = FakeSignals(fail={"green-flip"})
    body = signed_in(client(settings(tmp_path), sig)).get("/api/algos").json()
    actions = {a["id"]: a["today"]["action"] for a in body["algos"]}
    assert actions["green-flip"] == "error"
    assert actions["trend-rider"] == "no_entry"


def test_list_is_served_from_cache_on_repeat(tmp_path):
    sig = FakeSignals()
    c = signed_in(client(settings(tmp_path), sig))
    c.get("/api/algos")
    c.get("/api/algos")
    c.get("/api/algos/trend-rider")
    assert len(sig.calls) == 6
