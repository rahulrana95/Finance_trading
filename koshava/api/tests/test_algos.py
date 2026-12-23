from koshava.algos import ALGOS, BY_ID, results, summary_line
from koshava.config import REPO_ROOT
from koshava.constants import MIN_CREDIT_POINTS, SPREAD_WIDTH_POINTS, AlgoKind, Stage
from tests.support.fakes import write_results

STRATEGIES = REPO_ROOT / "strategies"


def test_six_algos_with_unique_ids_and_real_folders():
    assert len(ALGOS) == 6
    assert len(BY_ID) == 6
    for a in ALGOS:
        assert (STRATEGIES / a.folder).is_dir(), a.folder
        assert (STRATEGIES / a.signal_folder / "signal.py").is_file(), a.signal_folder
        assert a.rules


def test_paper_candidates_are_trend_rider_and_momentum_rider():
    assert [a.id for a in ALGOS if a.stage is Stage.PAPER_CANDIDATE] == [
        "trend-rider",
        "momentum-rider",
    ]


def test_momentum_rider_is_the_only_stock_algo():
    assert [a.id for a in ALGOS if a.kind is AlgoKind.STOCKS] == ["momentum-rider"]
    mr = BY_ID["momentum-rider"]
    assert mr.has_backtest
    res = results(STRATEGIES, mr)
    assert res is not None
    assert res["kind"] == "stocks"
    assert res["summary"]["trades"] == len([t for t in res["trades"] if t["exit"]])
    assert (STRATEGIES / mr.folder / "universe.json").is_file()


def test_rules_use_the_shared_constants():
    tr = " ".join(BY_ID["trend-rider"].rules)
    assert f"under {MIN_CREDIT_POINTS} points" in tr
    assert f"{SPREAD_WIDTH_POINTS} points lower" in tr
    assert "{" not in " ".join(r for a in ALGOS for r in a.rules)


def test_up_pilot_runs_swing_pilot_with_calls_off():
    up = BY_ID["up-pilot"]
    assert up.signal_folder == BY_ID["swing-pilot"].signal_folder
    assert up.signal_kwargs == {"calls": False}


def test_real_results_files_load_for_algos_with_a_backtest():
    for a in ALGOS:
        res = results(STRATEGIES, a)
        assert (res is not None) == a.has_backtest, a.id


def test_results_missing_bad_or_wrong_shape_give_none(tmp_path):
    tr = BY_ID["trend-rider"]
    assert results(tmp_path, tr) is None
    (tmp_path / tr.folder).mkdir()
    (tmp_path / tr.folder / "results.json").write_text("{bad")
    assert results(tmp_path, tr) is None
    (tmp_path / tr.folder / "results.json").write_text("[1]")
    assert results(tmp_path, tr) is None
    write_results(tmp_path, tr.folder)
    assert results(tmp_path, tr) is not None


def test_algo_without_backtest_never_reads_a_file(tmp_path):
    cp = BY_ID["cross-pilot"]
    write_results(tmp_path, cp.folder)
    assert results(tmp_path, cp) is None


def test_summary_line():
    assert summary_line(None) == "no backtest yet"
    assert summary_line({"summary": {"avgRoiPct": 21.78}}) == "backtest +21.8% a year"
    assert summary_line({"summary": {"avgRoiPct": -3}}) == "backtest -3.0% a year"
