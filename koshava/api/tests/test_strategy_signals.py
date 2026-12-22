"""StrategySignals against small stand-in strategy folders (no network, no real data)."""

from datetime import UTC, datetime

import pytest

from koshava.algos import BY_ID
from koshava.decisions import DATA_OWNER, StrategySignals

NOW = datetime(2026, 12, 22, 20, 0, tzinfo=UTC)  # already 23 Dec in IST

SIGNAL = """
import datetime as dt
CALLS = []
REFRESHED = []
def refresh():
    REFRESHED.append(1)
def decide(day, *, now, **kw):
    CALLS.append((day, now, kw))
    return {"action": "NO ENTRY", "now": now.isoformat(), "kw": kw}
"""


@pytest.fixture
def strategies(tmp_path):
    for folder in {a.signal_folder for a in BY_ID.values()} | {DATA_OWNER}:
        (tmp_path / folder).mkdir(exist_ok=True)
        (tmp_path / folder / "signal.py").write_text(SIGNAL)
    return tmp_path


def test_decide_passes_the_ist_date_and_the_algo_options(strategies):
    s = StrategySignals(strategies)
    out = s.decide(BY_ID["up-pilot"], NOW)
    assert out == {"action": "NO ENTRY", "now": "2026-12-23", "kw": {"calls": False}}


def test_modules_load_once(strategies):
    s = StrategySignals(strategies)
    s.decide(BY_ID["swing-pilot"], NOW)
    s.decide(BY_ID["up-pilot"], NOW)
    module = s._module(BY_ID["swing-pilot"].signal_folder)
    assert len(module.CALLS) == 2


def test_refresh_calls_the_data_owner(strategies):
    s = StrategySignals(strategies)
    s.refresh()
    assert s._module(DATA_OWNER).REFRESHED == [1]


def test_missing_folder_raises(tmp_path):
    with pytest.raises(FileNotFoundError):
        StrategySignals(tmp_path).decide(BY_ID["trend-rider"], NOW)


def test_unloadable_path_raises(tmp_path, monkeypatch):
    monkeypatch.setattr("importlib.util.spec_from_file_location", lambda *_a, **_k: None)
    with pytest.raises(FileNotFoundError):
        StrategySignals(tmp_path).refresh()
