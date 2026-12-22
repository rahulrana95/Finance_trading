"""Why a stock fell: rules on public numbers."""

from datetime import date, timedelta

import pytest

from steady.core.why import (
    Drop,
    big_drops,
    change_pct,
    close_on,
    liquidity,
    main_cause,
    peak_index,
    sector_change,
    size_by_rank,
    yoy_pct,
)

DAYS = [date(2026, 1, 1) + timedelta(days=i) for i in range(5)]


def test_close_on_a_day_or_the_last_day_before_it():
    closes = [10.0, 11.0, 12.0, 13.0, 14.0]
    assert close_on(DAYS, closes, DAYS[2]) == 12.0
    assert close_on(DAYS, closes, DAYS[4] + timedelta(days=9)) == 14.0
    assert close_on(DAYS, closes, DAYS[0] - timedelta(days=1)) is None


def test_change_needs_both_ends_and_a_positive_start():
    assert change_pct(100.0, 62.0) == -38.0
    assert change_pct(None, 1.0) is None
    assert change_pct(1.0, None) is None
    assert change_pct(0.0, 1.0) is None


def test_the_peak_is_the_latest_highest_close_in_the_last_year():
    assert peak_index([5.0, 9.0, 9.0, 4.0]) == 2
    assert peak_index([99.0] + [1.0] * 250 + [3.0] + [1.0] * 50) == 251  # 99 is too old


def test_a_quarter_against_the_same_quarter_a_year_earlier():
    assert yoy_pct([16.0, 12.0, 19.0, 7.0, 3.0]) == -81.2
    assert yoy_pct([1.0, 2.0, 3.0, 4.0]) is None  # not five quarters
    assert yoy_pct([None, 1.0, 1.0, 1.0, 2.0]) is None
    assert yoy_pct([1.0, 1.0, 1.0, 1.0, None]) is None
    assert yoy_pct([-5.0, 1.0, 1.0, 1.0, 2.0]) is None  # a loss a year ago


def test_the_biggest_drops_since_the_high_with_their_volume():
    closes = [100.0, 100.0, 85.0, 90.0, 81.0]
    volumes = [1000.0, 1000.0, 5000.0, 0.0, 2000.0]
    drops = big_drops(DAYS, closes, volumes, since=0)
    assert drops == (
        Drop("2026-01-03", -15.0, 5.0),
        Drop("2026-01-05", -10.0, 0.9),
    )
    assert big_drops(DAYS, closes, [0.0] * 5, since=0)[0].volume_times is None
    assert big_drops(DAYS, closes, volumes, since=3) == (Drop("2026-01-05", -10.0, 0.9),)


@pytest.mark.parametrize(
    ("sector", "revenue", "profit", "drops", "cause"),
    [
        (-30.0, None, None, (), "sector"),
        (-10.0, -2.0, -40.0, (), "earnings"),
        (None, -15.0, 5.0, (), "earnings"),
        (-10.0, 5.0, 5.0, (Drop("2026-01-03", -14.0, 3.0),), "shock"),
        (-10.0, None, None, (Drop("2026-01-03", -4.0, 1.0),), "valuation"),
        (None, None, None, (), "valuation"),
    ],
)
def test_the_main_cause_in_order_of_evidence(sector, revenue, profit, drops, cause):
    assert main_cause(50.0, sector, revenue, profit, drops) == cause


def test_liquidity_over_the_last_month():
    assert liquidity([10.0, 20.0], [100.0, 300.0]) == (3500.0, 200.0)
    assert liquidity([], []) == (0.0, 0.0)


def test_size_by_market_cap_rank():
    caps = {f"S{i}": float(1000 - i) for i in range(300)}
    sizes = size_by_rank(caps)
    assert (sizes["S0"], sizes["S99"], sizes["S100"], sizes["S249"], sizes["S250"]) == (
        "large",
        "large",
        "mid",
        "mid",
        "small",
    )


def test_the_sector_median_skips_unknown_peers():
    assert sector_change([-10.0, None, -30.0, -20.0]) == (-20.0, 3)
    assert sector_change([None]) == (None, 0)
