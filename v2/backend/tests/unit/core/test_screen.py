"""Falls from the 1-year high and the odds table built from them."""

from datetime import date, timedelta

import pytest

from steady.core.screen import (
    DipEvent,
    below_high_series,
    chance,
    confidence,
    dip_events,
    level_reached,
    market_state,
    odds_table,
    recoveries,
    recovery,
    worst_day_pct,
)

# 130 flat days, a 30% drop, six months 20% above the low, then 130 days 30% above it.
STORY = [100.0] * 130 + [70.0] + [84.0] * 126 + [91.0] * 130
NO_MARKET_FALL = ["fine"] * len(STORY)


def test_depth_needs_history_and_uses_the_highest_recent_close():
    depths = below_high_series([100.0] * 119 + [90.0, 110.0, 99.0])
    assert depths[:119] == [None] * 119
    assert depths[119] == pytest.approx(10.0)
    assert depths[120] == 0.0
    assert depths[121] == pytest.approx(10.0)


def test_an_old_high_drops_out_of_the_one_year_window():
    depths = below_high_series([200.0] + [100.0] * 252, window=252, min_history=1)
    assert depths[251] == pytest.approx(50.0)
    assert depths[252] == 0.0


@pytest.mark.parametrize(
    ("below", "level"),
    [(0, 0), (19.9, 0), (20, 20), (27, 25), (33, 30), (37, 35), (45, 40), (80, 50)],
)
def test_the_deepest_level_reached(below: float, level: float):
    assert level_reached(below) == level


def test_a_fall_is_recorded_once_per_level_with_what_followed():
    events = dip_events(STORY, NO_MARKET_FALL)
    assert [(e.index, e.level) for e in events] == [(130, 20.0), (130, 25.0), (130, 30.0)]
    first = events[0]
    assert list(first.best) == pytest.approx([20.0, 20.0, 20.0, 30.0])
    assert [first.end_12m, first.worst_12m] == pytest.approx([30.0, 20.0])
    assert first.market == "fine"
    assert first.back_days is None  # it never got back to 100
    assert first.day is None  # no dates given


def test_a_fall_knows_when_it_got_back_to_its_old_high_and_its_date():
    closes = [100.0] * 130 + [70.0] + [84.0] * 30 + [100.0] * 40
    days = [date(2020, 1, 1) + timedelta(days=i) for i in range(len(closes))]
    first = dip_events(closes, ["fine"] * len(closes), days=days)[0]
    assert (first.back_days, first.day) == (31, days[130])


def test_the_market_state_on_the_day_is_kept():
    flags = ["fine"] * 130 + ["deep"] + ["fine"] * 256
    assert {e.market for e in dip_events(STORY, flags)} == {"deep"}


def test_a_fall_with_six_months_but_not_a_year_has_no_year_result():
    events = dip_events(STORY[:300], NO_MARKET_FALL[:300])
    assert events[0].best[:3] == pytest.approx((20.0, 20.0, 20.0))
    assert (events[0].best[3], events[0].end_12m, events[0].worst_12m) == (None, None, None)
    short = dip_events(STORY[:200], NO_MARKET_FALL[:200])[0]
    assert short.best[1:] == (20.0, None, None)  # three months known, not six


def test_a_fall_less_than_a_month_old_is_left_out():
    assert dip_events(STORY[:150], NO_MARKET_FALL[:150]) == []


def test_a_second_fall_counts_only_after_the_stock_came_back_near_its_high():
    still_down = [100.0] * 130 + [70.0] + [72.0] * 100 + [65.0] + [72.0] * 130
    assert [
        e.index for e in dip_events(still_down, ["fine"] * len(still_down)) if e.level == 20
    ] == [130]
    recovered = [100.0] * 130 + [70.0] + [95.0] * 60 + [70.0] + [80.0] * 130
    again = [e.index for e in dip_events(recovered, ["fine"] * len(recovered)) if e.level == 20]
    assert again == [130, 191]


def test_a_fall_that_lasts_over_a_year_counts_again():
    long_fall = [100.0] * 130 + [70.0] + [79.0] * 252 + [50.0] + [60.0] * 130
    indexes = [e.index for e in dip_events(long_fall, ["fine"] * len(long_fall)) if e.level == 20]
    assert indexes == [130, 383]


def event(
    level: float,
    market: str,
    best: tuple[float | None, ...],
    end: float | None,
    worst: float | None,
):
    return DipEvent(0, level, market, best, end, worst, None)


EVENTS = [
    event(25, "deep", (3.0, 12.0, 25.0, 40.0), 35.0, -5.0),
    event(25, "deep", (6.0, 9.0, 12.0, 10.0), -8.0, -30.0),
    event(25, "deep", (2.0, 21.0, None, None), None, None),
    event(25, "fine", (1.0, 4.0, 9.0, 5.0), -20.0, -25.0),
]


AS_OF = date(2026, 12, 4)


def dated(years_ago: float, back_days: int | None, best_year: float | None) -> DipEvent:
    day = AS_OF - timedelta(days=round(years_ago * 365.25))
    return DipEvent(0, 25, "deep", (1.0, 2.0, 3.0, best_year), None, None, back_days, day)


def test_recovery_counts_falls_in_each_period_with_their_times():
    falls = [
        dated(1, 21, None),  # back in a month, too recent for a year result
        dated(2, None, 10.0),  # not back yet
        dated(4, 63, 25.0),
        dated(8, 252, 20.0),
        dated(12, 42, 50.0),  # older than ten years
        DipEvent(0, 25, "deep", (1.0, 2.0, 3.0, 4.0), None, None, 5, None),  # undated
    ]
    three, five, ten = recoveries(falls, AS_OF)
    assert (three.years, three.times, three.back, three.avg_months) == (3, 2, 1, 1.0)
    assert (three.rose_20_pct, three.with_year) == (0.0, 1)
    assert (five.times, five.back, five.fastest_months, five.slowest_months) == (3, 2, 1.0, 3.0)
    assert (five.avg_months, five.rose_20_pct) == (2.0, 50.0)
    assert (ten.times, ten.back, ten.slowest_months, ten.rose_20_pct) == (4, 3, 12.0, 66.7)


def test_recovery_of_no_falls_is_blank():
    empty = recovery([], AS_OF, 5)
    assert (empty.times, empty.back, empty.avg_months, empty.fastest_months) == (0, 0, None, None)
    assert (empty.slowest_months, empty.rose_20_pct, empty.with_year) == (None, None, 0)


def test_the_odds_table_counts_each_target_and_time():
    table = {(o.level, o.market): o for o in odds_table(EVENTS, steady_only=True, as_of=AS_OF)}
    assert len(table) == 18  # six fall depths, three market states
    deep = table[25.0, "deep"]
    assert (deep.steady_only, deep.events, deep.events_12m) == (True, 3, 2)
    assert (deep.higher_12m_pct, deep.fell_further_12m_pct) == (50.0, 50.0)
    assert len(deep.chances) == 20  # five targets, four times
    assert [r.years for r in deep.recovery] == [3, 5, 10]
    month = chance(deep, 5.0, 1)
    assert (month.hits, month.total, month.pct) == (1, 3, 33.3)
    assert chance(deep, 10.0, 3).hits == 2
    year = chance(deep, 20.0, 12)
    assert (year.hits, year.total, year.pct) == (1, 2, 50.0)
    assert year.low < 50.0 < year.high
    alone = table[25.0, "fine"]
    assert (alone.events, alone.higher_12m_pct, alone.fell_further_12m_pct) == (1, 0.0, 100.0)


def test_a_group_with_no_falls_shows_zeros():
    empty = odds_table([], steady_only=False, as_of=AS_OF)[0]
    assert (empty.events, empty.events_12m, empty.higher_12m_pct) == (0, 0, 0.0)
    assert {(c.total, c.pct, c.low, c.high) for c in empty.chances} == {(0, 0.0, 0.0, 0.0)}


def test_the_biggest_one_day_drop_in_the_last_year():
    assert worst_day_pct([100.0, 50.0, 55.0, 44.0]) == 50.0
    assert worst_day_pct([100.0, 50.0] + [50.0] * 252) == 0.0  # the drop is older than a year
    assert worst_day_pct([100.0, 101.0]) == 0.0
    assert worst_day_pct([100.0]) == 0.0


@pytest.mark.parametrize(
    ("below", "state"),
    [(0, "fine"), (9.9, "fine"), (10, "down"), (14.9, "down"), (15, "deep"), (40, "deep")],
)
def test_the_market_has_three_states(below: float, state: str):
    assert market_state(below) == state


@pytest.mark.parametrize(
    ("level", "market", "worst_day", "expected"),
    [
        (25, "deep", 8, "high"),
        (40, "deep", 8, "high"),
        (20, "deep", 8, "medium"),
        (40, "down", 8, "medium"),
        (40, "fine", 8, "low"),
        (40, "deep", 35, "low"),  # looks like a demerger, not a fall
    ],
)
def test_confidence_is_high_only_in_a_deep_market_fall(
    level: float, market: str, worst_day: float, expected: str
):
    assert confidence(level, market, worst_day, steady_business=True) == expected


def test_a_deep_fall_needs_a_steady_business_for_high_confidence():
    assert confidence(30, "deep", 5, steady_business=False) == "medium"
