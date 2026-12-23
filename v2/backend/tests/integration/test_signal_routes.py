"""The live-signals API, through the real app."""

from pydantic import SecretStr

from steady.adapters.dhan_quotes import DhanQuotes
from steady.config import Settings
from steady.main import live_quotes
from tests.conftest import FIXED_NOW, ClientFactory
from tests.support import FakeCandles, FakeQuotes, trend_bars

BARS = trend_bars()


def test_before_any_check_the_report_is_empty(make_client: ClientFactory):
    body = make_client(None).get("/api/signals").json()
    assert body["lastCheck"] is None
    assert (body["open"], body["closed"], body["buysToday"]) == ([], [], [])
    assert set(body["accuracy"]) == {"short", "medium", "long"}


def test_without_dhan_keys_a_check_reports_no_feed(make_client: ClientFactory):
    client = make_client(None)
    client.app.state.signals.tick()  # type: ignore[attr-defined]
    assert client.get("/api/signals").json()["lastCheck"]["status"].startswith("No live price")


def test_a_check_with_live_prices_records_paper_buys(make_client: ClientFactory):
    candles = FakeCandles({"TITAN": BARS, "^NSEI": BARS})
    quotes = FakeQuotes(lambda: FIXED_NOW, {"TITAN": BARS[-1].close + 2})
    client = make_client(None, candles=candles, quotes=quotes)
    client.app.state.signals.tick()  # type: ignore[attr-defined]
    body = client.get("/api/signals").json()
    assert body["lastCheck"]["status"] == "ok"
    assert [r["symbol"] for r in body["open"]] == ["TITAN"]
    assert body["buysToday"][0]["symbol"] == "TITAN"


def test_live_quotes_need_both_dhan_keys():
    assert live_quotes(Settings(), lambda: FIXED_NOW) is None
    assert live_quotes(Settings(dhan_client_id=SecretStr("c")), lambda: FIXED_NOW) is None
    both = Settings(dhan_client_id=SecretStr("c"), dhan_access_token=SecretStr("t"))
    assert isinstance(live_quotes(both, lambda: FIXED_NOW), DhanQuotes)
