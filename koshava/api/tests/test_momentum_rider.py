"""The real Momentum Rider signal.py on made-up prices (no network): shape the app relies on."""

import csv
import datetime as dt
import importlib.util
import sys

import pytest

from koshava.algos import BY_ID
from koshava.config import REPO_ROOT
from koshava.constants import Action
from koshava.decisions import normalize
from tests.support.fakes import T0

FOLDER = REPO_ROOT / "strategies" / BY_ID["momentum-rider"].signal_folder
DAYS = 300


def weekdays(end: dt.date, n: int) -> list[dt.date]:
    out: list[dt.date] = []
    d = end
    while len(out) < n:
        if d.weekday() < 5:
            out.append(d)
        d -= dt.timedelta(days=1)
    return out[::-1]


def write(path, days, start, step, volume=1000):
    with path.open("w", newline="") as f:
        w = csv.writer(f)
        w.writerow(["day", "close", "volume"])
        for i, d in enumerate(days):
            w.writerow([d.isoformat(), start + step * i, volume])


@pytest.fixture
def signal(tmp_path, monkeypatch):
    sys.path.insert(0, str(FOLDER))
    spec = importlib.util.spec_from_file_location("mr_signal_test", FOLDER / "signal.py")
    assert spec is not None
    assert spec.loader is not None
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    rider = module.rider
    monkeypatch.setattr(rider, "DATA", tmp_path)
    monkeypatch.setattr(rider, "refresh_async", lambda: False)
    yield module, rider, tmp_path
    sys.path.remove(str(FOLDER))


def test_without_prices_it_says_stale_and_never_enters(signal):
    module, _, _ = signal
    d = normalize(module.decide(None, now=dt.date(2026, 12, 23)), T0)
    assert d.action is Action.NO_ENTRY
    assert d.freshness.value == "stale"


def test_month_end_in_an_up_market_lists_the_strongest_stocks(signal):
    module, rider, data = signal
    end = dt.date(2026, 12, 31)
    days = weekdays(end, DAYS)
    write(data / "_NSEI.csv", days, 20000, 10)
    info = rider.universe()
    names = list(info)[:30]
    for i, s in enumerate(names):
        write(data / f"{s}.csv", days, 100, 0.1 * (i + 1), volume=10_000 - i)
    d = normalize(module.decide(None, now=end), T0)
    assert d.action is Action.ENTER
    assert d.next_check == "2026-12-31"
    assert 0 < len(d.stocks) <= 20
    assert d.stocks[0].rank == 1
    per_industry: dict[str, int] = {}
    for p in d.stocks:
        per_industry[p.industry] = per_industry.get(p.industry, 0) + 1
    assert max(per_industry.values()) <= 2


def test_mid_month_is_for_reference_and_a_falling_market_holds_no_stocks(signal):
    module, rider, data = signal
    mid = dt.date(2026, 12, 23)
    days = weekdays(mid, DAYS)
    write(data / "_NSEI.csv", days, 30000, -10)
    write(data / f"{next(iter(rider.universe()))}.csv", days, 100, 1)
    raw = module.decide(None, now=mid)
    d = normalize(raw, T0)
    assert d.action is Action.NO_ENTRY
    assert d.stocks == ()
    assert any("below" in r for r in d.reasons)
    assert d.warnings
    assert raw["watch"][0].startswith("Next monthly check: 2026-12-31")
