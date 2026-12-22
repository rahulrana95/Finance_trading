"""Build a minute-level cube of Nifty spot and nearest-weekly-expiry option prices.

Source: Hugging Face dataset thetrademarkk/india-index-options-1m (CC-BY-NC-4.0, research
use only), saved under data/intraday/. Output: data/intraday/cube.npz with
  days[D], expiry[D], dte[D], center[D], spot[D,375], opt[D,K,2,375]  (0=CE, 1=PE)
Minute m is 09:15 + m. Strikes are center + (k - HALF) * STEP. Option prices are 1-min
closes, forward-filled within the day; `age` holds minutes since the last real print so the
search can refuse stale entry prices. No look-ahead: nothing here mixes days.
"""

from __future__ import annotations

from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[2]
SRC = ROOT / "data" / "intraday"
MINUTES = 375  # 09:15 .. 15:29
STEP = 50
HALF = 50  # +/- 2,500 points around the 09:15 strike
K = 2 * HALF + 1


def minute_index(ts: pd.Series) -> np.ndarray:
    t = ts.dt.tz_convert("Asia/Kolkata")
    return (t.dt.hour * 60 + t.dt.minute - (9 * 60 + 15)).to_numpy()


def main() -> None:
    spot = pd.read_parquet(SRC / "NIFTY_spot.parquet", columns=["timestamp", "close", "trading_day"])
    spot["m"] = minute_index(spot["timestamp"])
    spot = spot[(spot.m >= 0) & (spot.m < MINUTES)]
    days = sorted(pd.to_datetime(spot.trading_day).dt.date.unique())
    day_ix = {d: i for i, d in enumerate(days)}
    s = np.full((len(days), MINUTES), np.nan, np.float32)
    s[[day_ix[d] for d in pd.to_datetime(spot.trading_day).dt.date], spot.m] = spot.close
    s = pd.DataFrame(s).ffill(axis=1).to_numpy(np.float32)

    files = sorted((SRC / "options").glob("*.parquet"))
    expiries = [pd.Timestamp(f.stem).date() for f in files]
    # nearest expiry on or after each day (weekly chain the market trades that day)
    exp_arr = np.array(expiries, dtype="datetime64[D]")
    day_arr = np.array(days, dtype="datetime64[D]")
    nearest = exp_arr[np.searchsorted(exp_arr, day_arr)]
    dte = np.busday_count(day_arr, nearest)  # trading days to expiry (holidays ignored)

    first = np.nanmin(np.where(np.isnan(s[:, :5]), np.inf, s[:, :5]), axis=1)
    center = (np.round(first / STEP) * STEP).astype(np.int32)
    opt = np.full((len(days), K, 2, MINUTES), np.nan, np.float32)
    age = np.full((len(days), K, 2, MINUTES), 9999, np.int16)

    for f, e in zip(files, expiries):
        mine = np.where(nearest == np.datetime64(e))[0]
        if not len(mine):
            continue
        o = pd.read_parquet(f, columns=["timestamp", "close", "trading_day", "strike", "option_type"])
        o["d"] = pd.to_datetime(o.trading_day).dt.date
        o = o[o.d.isin({days[i] for i in mine})]
        if o.empty:
            continue
        o["m"] = minute_index(o["timestamp"])
        o = o[(o.m >= 0) & (o.m < MINUTES)]
        di = o.d.map(day_ix).to_numpy()
        k = ((o.strike.to_numpy() - center[di]) / STEP).round().astype(int) + HALF
        ok = (k >= 0) & (k < K) & (o.strike.to_numpy() % STEP == 0)
        t = (o.option_type.to_numpy() == "PE").astype(int)
        opt[di[ok], k[ok], t[ok], o.m.to_numpy()[ok]] = o.close.to_numpy()[ok]
        print(e, len(mine), "days", int(ok.sum()), "bars")

    # forward-fill within each day and track staleness
    real = ~np.isnan(opt)
    idx = np.where(real, np.arange(MINUTES), -1)
    np.maximum.accumulate(idx, axis=-1, out=idx)
    filled = np.take_along_axis(opt, np.maximum(idx, 0), axis=-1)
    filled[idx < 0] = np.nan
    age = np.where(idx >= 0, np.arange(MINUTES) - idx, 9999).astype(np.int16)

    np.savez(
        SRC / "cube.npz",
        days=day_arr, expiry=nearest, dte=dte, center=center, spot=s, opt=filled, age=age,
    )
    print("days", len(days), days[0], days[-1], "cube", filled.shape)


if __name__ == "__main__":
    main()
