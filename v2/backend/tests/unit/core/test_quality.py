"""Is a company a steady, growing business?"""

import pytest

from steady.core.quality import growth_pct, judge
from tests.support import results


def test_steady_growth_passes_with_its_figures():
    q = judge(results(), financial=False)
    assert (q.passes, q.years, q.reasons) == (True, "FY2023-FY2026", ())
    assert (q.revenue_growth_pct, q.profit_growth_pct) == (11.9, 14.5)


@pytest.mark.parametrize(
    ("kwargs", "reason"),
    [
        ({"profit": (10.0, -1.0, 13.0, 15.0)}, "A loss in at least one year"),
        ({"revenue": (100.0, 102.0, 104.0, 106.0)}, "Revenue grew less than 8% a year"),
        ({"profit": (10.0, 10.5, 11.0, 11.5)}, "Profit grew less than 8% a year"),
        ({"revenue": (100.0, 150.0, 140.0, 170.0)}, "Revenue fell 5% or more in a year"),
        ({"profit": (10.0, 16.0, 14.0, 18.0)}, "Profit fell 10% or more in a year"),
        (
            {"cash_flow": (-1.0, 5.0, -2.0, 6.0)},
            "Cash from operations was negative in more than one year",
        ),
        ({"debt": 150.0}, "Debt is larger than shareholders' equity"),
    ],
)
def test_each_weakness_is_named(kwargs: dict[str, object], reason: str):
    q = judge(results(**kwargs), financial=False)  # type: ignore[arg-type]
    assert q.passes is False
    assert reason in q.reasons


def test_a_lender_is_not_judged_on_debt_or_cash_flow():
    q = judge(results(cash_flow=(-1.0, -1.0, -1.0, -1.0), debt=900.0), financial=True)
    assert q.passes is True


def test_unknown_debt_or_equity_is_not_held_against_it():
    assert judge(results(debt=None), financial=False).passes is True
    assert judge(results(equity=None), financial=False).passes is True


def test_a_missing_year_is_skipped_but_three_years_are_needed():
    q = judge(results(revenue=(None, 110.0, 125.0, 140.0)), financial=False)
    assert q.passes is True
    short = judge(results(revenue=(None, None, 125.0, 140.0)), financial=False)
    assert (short.passes, short.years, short.reasons) == (
        False,
        "",
        ("Fewer than three years of results available",),
    )


def test_a_loss_at_the_start_or_end_means_growth_cannot_be_measured():
    q = judge(results(profit=(-5.0, 11.0, 13.0, 15.0)), financial=False)
    assert q.profit_growth_pct is None
    assert "Profit grew less than 8% a year" in q.reasons
    assert growth_pct(100.0, 121.0, 2) == pytest.approx(10.0)
    assert growth_pct(100.0, 121.0, 0) is None
