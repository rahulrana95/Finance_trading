"""The algos: five Nifty option spreads and one stock rotation; what each one trades, its rules,
and its saved backtest results."""

from __future__ import annotations

import json
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any

from koshava.constants import (
    MIN_CREDIT_POINTS,
    SPREAD_WIDTH_POINTS,
    WALK_FORWARD_PCT,
    AlgoKind,
    Stage,
)


@dataclass(frozen=True)
class Algo:
    """One algo in strategies/. `signal_folder` holds the signal.py whose decide() runs it."""

    id: str
    name: str
    full_name: str
    trade: str
    folder: str
    signal_folder: str
    stage: Stage
    rules: tuple[str, ...]
    signal_kwargs: dict[str, Any] = field(default_factory=dict)
    has_backtest: bool = True
    walk_forward_pct: float | None = None
    kind: AlgoKind = AlgoKind.OPTIONS
    summary_text: str | None = None  # for algos whose backtest is not in results.json form


SPREAD = (
    "Sell the put 1% below the close (rounded down to 50); "
    f"buy the put {SPREAD_WIDTH_POINTS} points lower."
)
HOLD = "Nearest weekly expiry, hold to expiry. One position at a time."
EVENTS = "Skip Budget, RBI policy and election-result weeks (checked by you, not by code)."
STALE = "No entry when the price data is stale or missing."

ALGOS: tuple[Algo, ...] = (
    Algo(
        id="trend-rider",
        name="Trend Rider",
        full_name="Nifty 50 trend put spread",
        trade="Bull put spread",
        folder="nifty50_trend_put_spread_trend_rider",
        signal_folder="nifty50_trend_put_spread_trend_rider",
        stage=Stage.PAPER_CANDIDATE,
        walk_forward_pct=WALK_FORWARD_PCT,
        rules=(
            "Signal at the close: EMA 9 crosses above EMA 21, or the MACD (12, 26, 9) "
            "histogram turns green after red.",
            "Trend check: Nifty closes above its close 20 trading days earlier.",
            SPREAD,
            HOLD,
            f"Skip the trade when the credit is under {MIN_CREDIT_POINTS} points.",
            STALE,
            EVENTS,
        ),
    ),
    Algo(
        id="swing-pilot",
        name="Swing Pilot",
        full_name="Nifty 50 EMA two-way spread",
        trade="Put or call spread",
        folder="nifty50_ema_two_way_spread_swing_pilot",
        signal_folder="nifty50_ema_two_way_spread_swing_pilot",
        stage=Stage.RESEARCH,
        rules=(
            "Up: EMA 9 crosses above EMA 21 and Nifty is above its close 20 trading days "
            f"earlier: bull put spread, put 1% below, hedge {SPREAD_WIDTH_POINTS} points lower.",
            "Down: EMA 9 crosses below EMA 21 and Nifty is not above that close: bear call "
            f"spread, call 1% above (rounded up to 50), hedge {SPREAD_WIDTH_POINTS} points higher.",
            HOLD,
            STALE,
            EVENTS,
        ),
    ),
    Algo(
        id="up-pilot",
        name="Up Pilot",
        full_name="Nifty 50 EMA up spread",
        trade="Bull put spread",
        folder="nifty50_ema_up_spread_up_pilot",
        signal_folder="nifty50_ema_two_way_spread_swing_pilot",
        signal_kwargs={"calls": False},
        stage=Stage.RESEARCH,
        rules=(
            "EMA 9 crosses above EMA 21 and Nifty is above its close 20 trading days earlier.",
            SPREAD,
            HOLD,
            "Down crosses are not traded.",
            STALE,
            EVENTS,
        ),
    ),
    Algo(
        id="cross-pilot",
        name="Cross Pilot",
        full_name="Nifty 50 9/21 EMA cross spread",
        trade="Bull put spread",
        folder="nifty50_9_21_ema_cross_spread_cross_pilot",
        signal_folder="nifty50_9_21_ema_cross_spread_cross_pilot",
        stage=Stage.RESEARCH,
        has_backtest=False,
        rules=(
            "Signal: EMA 9 crosses above EMA 21 at the close, with Nifty above its 50-day average.",
            "Bull put spread in the next weekly expiry: put 1% below (or 2.5% for the safer "
            f"version), hedge {SPREAD_WIDTH_POINTS} points lower.",
            "Down crosses: no entry. Skip when India VIX rose sharply over 5 days.",
            "Hold to expiry; the hedge caps the loss.",
            STALE,
            EVENTS,
        ),
    ),
    Algo(
        id="green-flip",
        name="Green Flip",
        full_name="Nifty 50 MACD flip spread",
        trade="Bull put spread",
        folder="nifty50_macd_flip_spread_green_flip",
        signal_folder="nifty50_macd_flip_spread_green_flip",
        stage=Stage.RESEARCH,
        has_backtest=False,
        rules=(
            "Signal: the daily MACD (12, 26, 9) histogram closes green after a red bar, with "
            "Nifty above its 50-day average.",
            "Bull put spread in the next weekly expiry: put 1% below (or 2% for the safer "
            f"version), hedge {SPREAD_WIDTH_POINTS} points lower.",
            "Red flips: no entry.",
            "Hold to expiry; the hedge caps the loss.",
            STALE,
            EVENTS,
        ),
    ),
)

MOMENTUM_RIDER = Algo(
    id="momentum-rider",
    name="Momentum Rider",
    full_name="Nifty 500 momentum rotation",
    trade="Stocks, delivery",
    folder="stocks_momentum_rotation_momentum_rider",
    signal_folder="stocks_momentum_rotation_momentum_rider",
    stage=Stage.PAPER_CANDIDATE,
    kind=AlgoKind.STOCKS,
    has_backtest=False,
    summary_text="backtest +13.1% a year, worst fall -10.7% (expect about 10%)",
    rules=(
        "Universe: the 200 most traded Nifty 500 stocks (median daily value, past year).",
        "Score: return over the last 6 months, skipping the most recent month.",
        "Invest only while Nifty closes above its 200-day average; below it, sell all and "
        "keep the money in a liquid fund.",
        "Hold the top 20, at most 2 per industry, 2.5% of capital each: half the capital in "
        "stocks, half in a liquid fund.",
        "Sell a stock when it leaves the top 40, or before it has been held 6 months.",
        "Trade once a month: the last trading day's close decides; place limit orders the "
        "next morning. Delivery only, long only.",
        "No new buys when the price data is stale or missing.",
    ),
)

ALGOS = (*ALGOS, MOMENTUM_RIDER)

BY_ID = {a.id: a for a in ALGOS}


def results(strategies_dir: Path, algo: Algo) -> dict[str, Any] | None:
    """The algo's results.json (from strategies/export_results.py), or None if it has none."""
    if not algo.has_backtest:
        return None
    path = strategies_dir / algo.folder / "results.json"
    try:
        data = json.loads(path.read_text())
    except (OSError, ValueError):
        return None
    return data if isinstance(data, dict) else None


def summary_line(res: dict[str, Any] | None) -> str:
    """One short line for the algo list, e.g. 'backtest +21.8% a year'."""
    if res is None:
        return "no backtest yet"
    avg = float(res["summary"]["avgRoiPct"])
    return f"backtest {avg:+.1f}% a year"
