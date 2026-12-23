"""The three horizon rules on synthetic daily bars."""

from steady.signals.rules import LongMomentum, MediumPullback, ShortBreakout, View
from tests.support import trend_bars

BARS = trend_bars()  # rising; last close 205
LAST = BARS[-1].close


def test_short_buys_a_breakout_in_an_uptrend():
    setup = ShortBreakout().setup(View(BARS, LAST + 2, True))
    assert setup is not None
    assert setup.horizon == "short"
    assert setup.stop < LAST + 2 < setup.target
    assert setup.target - (LAST + 2) == 2 * (LAST + 2 - setup.stop)
    assert setup.reasons[0].startswith("Broke above its 10-day high")


def test_short_needs_a_breakout_and_enough_history():
    assert ShortBreakout().setup(View(BARS, LAST, True)) is None
    assert ShortBreakout().setup(View(BARS[:20], LAST + 2, True)) is None


def test_short_exits_below_its_20_day_average():
    rule = ShortBreakout()
    assert rule.exit_signal(View(BARS, LAST, True)) is None
    assert rule.exit_signal(View(BARS, LAST - 10, True)) == "Fell below its 20-day average"


def test_medium_buys_a_pullback_in_a_strong_trend():
    setup = MediumPullback().setup(View(BARS, LAST - 2, True))
    assert setup is not None
    assert setup.horizon == "medium"
    assert setup.reasons[1] == "Pulled back to its 20-day average"


def test_medium_refuses_without_pullback_trend_or_history():
    rule = MediumPullback()
    assert rule.setup(View(BARS, LAST + 2, True)) is None  # not a pullback
    assert rule.setup(View(trend_bars(up=0.6), 120, True)) is None  # too slow a rise
    assert rule.setup(View(BARS[:100], LAST - 2, True)) is None


def test_medium_exits_below_its_50_day_average():
    rule = MediumPullback()
    assert rule.exit_signal(View(BARS, LAST, True)) is None
    assert rule.exit_signal(View(BARS, LAST - 30, True)) == "Fell below its 50-day average"


def test_long_buys_momentum_near_the_high_in_an_up_market():
    setup = LongMomentum().setup(View(BARS, LAST, True))
    assert setup is not None
    assert setup.stop == LAST * 0.85
    assert setup.target == LAST * 1.4


def test_long_refuses_in_a_down_market_weak_momentum_far_from_high_or_short_history():
    rule = LongMomentum()
    assert rule.setup(View(BARS, LAST, False)) is None
    assert rule.setup(View(trend_bars(up=0.6), 120, True)) is None
    assert rule.setup(View(BARS, LAST * 0.8, True)) is None
    assert rule.setup(View(BARS[:200], LAST, True)) is None


def test_long_exits_below_its_200_day_average():
    rule = LongMomentum()
    assert rule.exit_signal(View(BARS, LAST, True)) is None
    assert rule.exit_signal(View(BARS, 100, True)) == "Fell below its 200-day average"
