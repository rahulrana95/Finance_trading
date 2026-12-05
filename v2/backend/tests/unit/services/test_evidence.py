"""The plain-word reasons behind a confidence."""

from steady.core.quality import Quality
from steady.core.screen import Chance, Odds
from steady.domain import ScreenRow
from steady.services.evidence import build_evidence
from steady.services.screener import NO_WHY

STEADY = Quality(True, "FY2023-FY2026", 12.4, 15.6, ())
SHRINKING = Quality(
    False,
    "FY2023-FY2026",
    -3.0,
    None,
    ("Revenue fell 5% or more in a year", "A loss in at least one year"),
)


def odds(events: int, steady: bool, by_months: dict[int, float]) -> Odds:
    cells = tuple(
        Chance(
            target,
            months,
            0,
            events,
            by_months.get(months, 0.0) if target == 20.0 else 0.0,
            80.0,
            99.0,
        )
        for target in (5.0, 10.0, 20.0, 30.0, 40.0)
        for months in (1, 3, 6, 12)
    )
    return Odds(30.0, "deep", steady, events, events, 94.0, 35.0, cells, ())


GOOD = odds(107, True, {3: 45.0, 6: 73.0, 12: 96.0})
WEAK = odds(1335, False, {3: 33.0, 6: 50.0, 12: 62.0})
NONE = odds(0, False, {})


def row(
    below: float, high: float, level: float, worst_day: float, quality: Quality = STEADY
) -> ScreenRow:
    return ScreenRow(
        "X",
        "X",
        "X",
        1.0,
        "2026-11-17",
        high,
        below,
        level,
        0,
        0,
        0,
        (),
        worst_day,
        quality,
        "",
        (),
        None,
        "",
        0.0,
        0.0,
        NO_WHY,
    )


def test_everything_in_favour():
    items = build_evidence(row(32.4, 1250.0, 30.0, 6.2), "deep", 17.3, GOOD)
    assert [e.met for e in items] == [True] * 6
    assert [e.label for e in items] == [
        "The whole market is in a fall",
        "The market fall is deep (15% or more)",
        "The stock has fallen 25% or more",
        "A steady, growing business",
        "No sign of a demerger or split",
        "Similar falls usually rose 20% within a year",
    ]
    assert (
        items[0].detail == "Nifty is 17.3% below its 1-year high; a market-wide fall starts at 10%."
    )
    assert items[2].detail == "It is 32.4% below its 1-year high of 1,250."
    assert items[3].detail == (
        "Over FY2023-FY2026 revenue grew 12% a year and profit 16% a year, with no falling year."
    )
    assert items[4].detail == "Its biggest one-day drop in the last year was 6%."
    assert items[5].detail == (
        "107 past falls like this (steady businesses): 45% rose 20% within 3 months, "
        "73% within 6 months and 96% within a year (likely range 80-99%); "
        "35% fell another 20% first."
    )


def test_a_stock_that_fell_alone_and_looks_like_a_demerger():
    items = build_evidence(row(22.0, 500.0, 20.0, 62.0, SHRINKING), "fine", 2.0, WEAK)
    assert [e.met for e in items] == [False] * 6
    assert items[3].detail == "Revenue fell 5% or more in a year; A loss in at least one year."
    assert "(all stocks)" in items[5].detail


def test_a_market_fall_that_is_not_deep():
    assert [e.met for e in build_evidence(row(26.0, 500.0, 25.0, 5.0), "down", 11.0, GOOD)][:2] == [
        True,
        False,
    ]


def test_without_past_falls_there_is_nothing_to_compare():
    last = build_evidence(row(45.0, 500.0, 40.0, 5.0), "deep", 16.0, NONE)[5]
    assert (last.met, last.detail) == (False, "No past fall like this to compare with.")
