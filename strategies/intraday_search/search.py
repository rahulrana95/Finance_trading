"""Intraday Nifty option-selling search with walk-forward selection (research only).

Every combination of
  signal (34: 16 technical signals x trend/fade, plus always-up / always-down)
  x structure (bull put / bear call spreads, iron condors, iron flies)
  x entry time (9) x stop (5) x target (3) x days-to-expiry filter (3)
is simulated on 1-minute option prices, exit by 15:15 the same day. Then a selection rule
fixed BEFORE looking at results picks winners using only past data (anchored yearly
walk-forward); the reported number is what that rule earned on the years it had not seen.

Fills: 1-min close, minus/plus slippage max(0.5 pt, 1% of price) per leg, doubled on stop
exits. Costs from backend/src/fintrade/core/charges.py rates by date (STT, exchange, SEBI,
stamp, IPFT, GST) plus Rs 20 per order. Size: every trade risks 1% of Rs 50 L capital at
its maximum loss, so 1 R = 1% of capital and yearly R = yearly return in %.

This is research outside AGENTS.md section 1 (intraday, nearest expiry, expiry day,
several structures). Nothing here can be traded until the owner changes those rules in
their own commit and it passes 8 weeks of paper trading.
"""

from __future__ import annotations

import itertools
import json
import os
from dataclasses import dataclass
from datetime import date
from pathlib import Path

import numpy as np
import pandas as pd

from fintrade.core.charges import rates_on

ROOT = Path(__file__).resolve().parents[2]
CUBE = ROOT / "data" / "intraday" / "cube.npz"
OUT = Path(__file__).resolve().parent

CAPITAL = 5_000_000.0
RISK = 0.01 * CAPITAL  # rupees at max loss per trade = 1 R
BROKERAGE = 20.0
STEP, HALF = 50, 50
EXIT_MIN = 360  # 15:15
MAX_ENTRY_AGE = 5  # minutes; older last print = no trade
MIN_CREDIT = 1.0  # points
# Slippage per leg per side = max(SLIP_MIN points, SLIP_PCT of price). No bid/ask in the data,
# so results are reported for several levels (SCENARIO env var).
SCENARIOS = {
    "harsh": (0.5, 0.01, 1.0),  # min points, share of price, cost multiplier
    "realistic": (0.1, 0.005, 1.0),
    "light": (0.05, 0.0025, 1.0),
    "frictionless": (0.0, 0.0, 0.0),  # no slippage, no costs: is there any edge at all?
}
SCENARIO = os.environ.get("SCENARIO", "realistic")
SLIP_MIN, SLIP_PCT, COST_MULT = SCENARIOS[SCENARIO]

ENTRIES = {"09:20": 5, "09:30": 15, "09:45": 30, "10:00": 45, "10:30": 75,
           "11:00": 105, "12:00": 165, "13:00": 225, "14:00": 285}  # fmt: skip
STOPS = (0.5, 1.0, 1.5, 2.0, None)  # loss as a multiple of credit
TARGETS = (0.5, 0.8, None)  # profit as a share of credit
DTE_FILTERS = {"all": (0, 4), "expiry_day": (0, 0), "not_expiry": (1, 4)}
TIMEFRAMES = (1, 5, 15, 30)


@dataclass(frozen=True)
class Struct:
    name: str
    legs: tuple[tuple[int, float, int, int], ...]  # (type 0=CE 1=PE, pct offset, extra pts, sign)
    width: int  # points at risk before credit
    side: int  # +1 bullish, -1 bearish, 0 neutral


def _structs() -> list[Struct]:
    out: list[Struct] = []
    for d, w in itertools.product((0.0, 0.005, 0.01), (100, 200)):
        out.append(Struct(f"BPS d{d:.1%} w{w}", ((1, -d, 0, -1), (1, -d, -w, +1)), w, +1))
        out.append(Struct(f"BCS d{d:.1%} w{w}", ((0, d, 0, -1), (0, d, w, +1)), w, -1))
    for w in (200, 400):
        out.append(Struct(f"IF w{w}", ((0, 0, 0, -1), (1, 0, 0, -1), (0, 0, w, 1), (1, 0, -w, 1)), w, 0))
    for d in (0.005, 0.01, 0.015):
        out.append(Struct(f"IC d{d:.1%} w200",
                          ((0, d, 0, -1), (1, -d, 0, -1), (0, d, 200, 1), (1, -d, -200, 1)), 200, 0))  # fmt: skip
    return out


STRUCTS = _structs()
EXITS = list(itertools.product(STOPS, TARGETS))


def slip(p: np.ndarray) -> np.ndarray:
    return np.maximum(SLIP_MIN, SLIP_PCT * p)


def outcomes(z: dict, day_rates: np.ndarray) -> np.ndarray:
    """R per (day, entry, struct, exit rule); NaN where no valid trade."""
    opt, age, spot, center = z["opt"], z["age"], z["spot"], z["center"]
    n = len(spot)
    rows = np.arange(n)
    res = np.full((n, len(ENTRIES), len(STRUCTS), len(EXITS)), np.nan, np.float32)
    stt, exch, other, stamp = day_rates.T  # fractions of turnover
    for ei, e in enumerate(ENTRIES.values()):
        s_e = spot[:, e]
        for si, st in enumerate(STRUCTS):
            paths, ok = [], np.isfinite(s_e)
            ks = []
            for t, pct, extra, sign in st.legs:
                strike = np.round(s_e * (1 + pct) / STEP) * STEP + extra
                k = np.round((strike - center) / STEP).astype(np.int64) + HALF
                inside = (k >= 0) & (k <= 2 * HALF)
                kk = np.clip(k, 0, 2 * HALF)
                ok &= inside & (age[rows, kk, t, e] <= MAX_ENTRY_AGE)
                paths.append(opt[rows, kk, t, e : EXIT_MIN + 1])  # [n, T]
                ks.append(sign)
            p = np.stack(paths, 1)  # [n, L, T]
            ok &= np.isfinite(p).all(axis=(1, 2)) & (p[:, :, 0] > 0).all(axis=1)
            sign = np.array(ks)[None, :, None]
            short = sign < 0
            # entry: sell shorts at price - slip, buy longs at price + slip
            p0 = p[:, :, 0]
            sl0 = slip(p0)
            credit = (np.where(short[:, :, 0], p0 - sl0, -(p0 + sl0))).sum(1)
            maxloss = st.width - credit
            ok &= (credit >= MIN_CREDIT) & (maxloss > 0)
            qty = np.where(ok, RISK / np.where(maxloss > 0, maxloss, 1), 0)
            value = (np.where(short, p, -p)).sum(1)  # cost to close at mid, [n, T]
            sl_t = slip(p).sum(1)  # exit slippage at each minute
            entry_turn = p0.sum(1)
            entry_sell = np.where(short[:, :, 0], p0, 0).sum(1)
            entry_buy = entry_turn - entry_sell
            pnl_mid = credit[:, None] - value  # points per unit before exit slip
            legs = len(st.legs)
            for xi, (stop, target) in enumerate(EXITS):
                hit = np.zeros_like(pnl_mid, dtype=bool)
                hit_stop = np.zeros_like(hit)
                if stop is not None:
                    hit_stop = pnl_mid[:, 1:] <= -stop * credit[:, None]
                    hit_stop = np.concatenate([np.zeros((n, 1), bool), hit_stop], 1)
                    hit |= hit_stop
                if target is not None:
                    hit_t = pnl_mid[:, 1:] >= target * credit[:, None]
                    hit |= np.concatenate([np.zeros((n, 1), bool), hit_t], 1)
                hit[:, -1] = True
                x = hit.argmax(1)
                stopped = hit_stop[rows, x]
                xs = sl_t[rows, x] * np.where(stopped, 2.0, 1.0)
                pts = pnl_mid[rows, x] - xs
                px = p[rows, :, x]  # [n, L]
                exit_sell = np.where(short[:, :, 0], 0, px).sum(1)  # longs sold at exit
                exit_buy = np.where(short[:, :, 0], px, 0).sum(1)
                turn = entry_turn + px.sum(1)
                costs_unit = (stt * (entry_sell + exit_sell) + exch * turn + other * turn
                              + stamp * (entry_buy + exit_buy))  # fmt: skip
                gst_brok = BROKERAGE * 2 * legs * 1.18 * COST_MULT
                rupees = qty * (pts - COST_MULT * costs_unit) - gst_brok
                res[:, ei, si, xi] = np.where(ok, rupees / RISK, np.nan)
    return res


def rate_table(days: np.ndarray) -> np.ndarray:
    out = []
    for d in pd.to_datetime(days).date:
        r = rates_on(d)
        gst = float(r.gst_pct) / 100
        out.append((float(r.stt_sell_pct) / 100,
                    float(r.exchange_pct) / 100 * (1 + gst),
                    (float(r.sebi_pct) + float(r.ipft_pct)) / 100 * (1 + gst),
                    float(r.stamp_buy_pct) / 100))  # fmt: skip
    return np.array(out)


# ---------------------------------------------------------------- signals (no look-ahead)


def _ema(x: np.ndarray, n: int) -> np.ndarray:
    return pd.Series(x).ewm(span=n, adjust=False).mean().to_numpy()


def _rsi(x: np.ndarray, n: int = 14) -> np.ndarray:
    d = np.diff(x, prepend=x[0])
    up = pd.Series(np.maximum(d, 0)).ewm(alpha=1 / n, adjust=False).mean()
    dn = pd.Series(np.maximum(-d, 0)).ewm(alpha=1 / n, adjust=False).mean()
    return (100 - 100 / (1 + up / dn.replace(0, np.nan))).fillna(50).to_numpy()


def _supertrend(h: np.ndarray, lo: np.ndarray, c: np.ndarray, n: int = 10, m: float = 3.0) -> np.ndarray:
    pc = np.concatenate([[c[0]], c[:-1]])
    tr = np.maximum.reduce([h - lo, np.abs(h - pc), np.abs(lo - pc)])
    atr = pd.Series(tr).ewm(alpha=1 / n, adjust=False).mean().to_numpy()
    mid = (h + lo) / 2
    ub, lb = mid + m * atr, mid - m * atr
    d = np.ones(len(c))
    fu, fl = ub.copy(), lb.copy()
    for i in range(1, len(c)):
        fu[i] = ub[i] if ub[i] < fu[i - 1] or c[i - 1] > fu[i - 1] else fu[i - 1]
        fl[i] = lb[i] if lb[i] > fl[i - 1] or c[i - 1] < fl[i - 1] else fl[i - 1]
        d[i] = 1 if c[i] > fu[i - 1] else -1 if c[i] < fl[i - 1] else d[i - 1]
    return d


def signals(spot: np.ndarray) -> dict[str, np.ndarray]:
    """name -> [days, entries] direction in {-1, 0, +1}, using only minutes before entry."""
    n, _ = spot.shape
    ent = np.array(list(ENTRIES.values()))
    out: dict[str, np.ndarray] = {}
    op = spot[:, 0]
    close = spot[:, EXIT_MIN + 14]  # 15:29
    prev_close = np.concatenate([[np.nan], close[:-1]])
    prev_open = np.concatenate([[np.nan], op[:-1]])
    last = spot[:, ent - 1]  # last completed minute before entry
    out["always_up"] = np.ones((n, len(ent)))
    out["always_down"] = -np.ones((n, len(ent)))
    mv = (last - op[:, None]) / op[:, None]
    out["day_move"] = np.where(mv > 0.001, 1, np.where(mv < -0.001, -1, 0))
    for w in (15, 30):
        hi, lo = spot[:, :w].max(1), spot[:, :w].min(1)
        sig = np.where(last > hi[:, None], 1, np.where(last < lo[:, None], -1, 0))
        sig[:, ent < w] = 0
        out[f"orb{w}"] = sig
    gap = (op - prev_close) / prev_close
    g = np.where(gap > 0.003, 1, np.where(gap < -0.003, -1, 0))
    out["gap"] = np.repeat(g[:, None], len(ent), 1)
    pdv = np.sign(prev_close - prev_open)
    out["prev_day"] = np.repeat(np.nan_to_num(pdv)[:, None], len(ent), 1)
    c20 = pd.Series(close).shift(21).to_numpy()
    tr = np.sign(np.nan_to_num(prev_close - c20))
    out["trend20"] = np.repeat(tr[:, None], len(ent), 1)
    for tf in TIMEFRAMES:
        nb = 375 // tf
        b = spot[:, : nb * tf].reshape(n, nb, tf)
        c, h, lo = b[:, :, -1].ravel(), b.max(2).ravel(), b.min(2).ravel()
        ema = np.sign(_ema(c, 9) - _ema(c, 21)).reshape(n, nb)
        rsi = _rsi(c).reshape(n, nb)
        rs = np.where(rsi > 60, 1, np.where(rsi < 40, -1, 0))
        st = _supertrend(h, lo, c).reshape(n, nb)
        # last bar fully completed before the entry minute; if none today, yesterday's last
        j = ent // tf - 1
        for name, arr in (("ema", ema), ("rsi", rs), ("st", st)):
            today = arr[:, np.maximum(j, 0)]
            yday = np.concatenate([[0], arr[:-1, -1]])[:, None]
            out[f"{name}{tf}"] = np.where(j[None, :] >= 0, today, yday)
    return {k: np.nan_to_num(v).astype(np.int8) for k, v in out.items()}


# ---------------------------------------------------------------- combos and stats


def combos(sigs: dict[str, np.ndarray]) -> list[tuple]:
    """(kind, signal, mode, struct_ix or pair, entry_ix, exit_ix, dte_filter)."""
    dir_pairs = [(i, j) for i, s in enumerate(STRUCTS) if s.side == 1
                 for j, t in enumerate(STRUCTS) if t.side == -1 and t.name[3:] == s.name[3:]]  # fmt: skip
    neutral = [i for i, s in enumerate(STRUCTS) if s.side == 0]
    out = []
    for name in sigs:
        modes = ("trend",) if name.startswith("always") else ("trend", "fade")
        for mode, pair, ei, xi, df in itertools.product(
            modes, dir_pairs, range(len(ENTRIES)), range(len(EXITS)), DTE_FILTERS
        ):
            out.append(("dir", name, mode, pair, ei, xi, df))
    for name in ["always"] + [k for k in sigs if not k.startswith("always")]:
        for si, ei, xi, df in itertools.product(neutral, range(len(ENTRIES)), range(len(EXITS)), DTE_FILTERS):
            out.append(("neutral", name, "flat" if name != "always" else "all", si, ei, xi, df))
    return out


def daily_r(c: tuple, res: np.ndarray, sigs: dict, dte: np.ndarray) -> np.ndarray:
    kind, name, mode, s, ei, xi, df = c
    lo, hi = DTE_FILTERS[df]
    on = (dte >= lo) & (dte <= hi)
    if kind == "dir":
        d = sigs[name][:, ei] * (-1 if mode == "fade" else 1)
        r = np.where(d > 0, res[:, ei, s[0], xi], np.where(d < 0, res[:, ei, s[1], xi], np.nan))
    else:
        r = res[:, ei, s, xi]
        if name != "always":
            r = np.where(sigs[name][:, ei] == 0, r, np.nan)
    return np.where(on, r, np.nan)


def describe(c: tuple) -> str:
    kind, name, mode, s, ei, xi, df = c
    stop, tgt = EXITS[xi]
    ent = list(ENTRIES)[ei]
    st = (f"{STRUCTS[s[0]].name[4:]} spread (put if up, call if down)" if kind == "dir"
          else STRUCTS[s].name)  # fmt: skip
    sig = f"{name} {mode}" if kind == "dir" else ("every day" if name == "always" else f"{name} flat")
    return (f"{sig} | {st} | enter {ent} | stop {stop if stop else 'none'}x credit | "
            f"target {f'{tgt:.0%}' if tgt else 'none'} | {df}")


def stats(r: np.ndarray) -> dict:
    t = r[np.isfinite(r)]
    if len(t) == 0:
        return {"trades": 0, "total": 0.0, "mean": 0.0, "win": 0.0, "t": 0.0, "maxdd": 0.0, "worst": 0.0}
    eq = np.cumsum(t)
    dd = float((np.maximum.accumulate(np.concatenate([[0], eq]))[1:] - eq).max())
    sd = t.std(ddof=1) if len(t) > 1 else 0
    return {"trades": len(t), "total": float(t.sum()), "mean": float(t.mean()),
            "win": float((t > 0).mean()), "t": float(t.mean() / sd * np.sqrt(len(t))) if sd > 0 else 0.0,
            "maxdd": dd, "worst": float(t.min())}  # fmt: skip


def main() -> None:
    z = dict(np.load(CUBE))
    keep = np.isfinite(z["spot"][:, 5]) & (z["dte"] <= 4)
    z = {k: v[keep] for k, v in z.items()}
    days = pd.to_datetime(z["days"])
    print("days", len(days), days[0].date(), days[-1].date())
    res = outcomes(z, rate_table(z["days"]))
    np.save(OUT / f"outcomes_{SCENARIO}.npy", res)
    sigs = signals(z["spot"])
    cs = combos(sigs)
    print("combos", len(cs))
    R = np.empty((len(cs), len(days)), np.float32)  # [combos, days]
    for i, c in enumerate(cs):
        R[i] = daily_r(c, res, sigs, z["dte"])
    np.save(OUT / f"combo_r_{SCENARIO}.npy", R.astype(np.float16))
    with open(OUT / "combos.json", "w") as f:
        json.dump([[c[0], c[1], c[2], c[3], c[4], c[5], c[6]] for c in cs], f)
    walk_forward(R, cs, days)


# ---------------------------------------------------------------- walk-forward

TEST_YEARS = (2023, 2024, 2025, 2026)
MIN_TRAIN_TRADES = 60


def half_years(days: pd.DatetimeIndex) -> np.ndarray:
    return np.asarray(days.year * 2 + (days.month > 6))


def select(R: np.ndarray, train: np.ndarray, hy: np.ndarray) -> np.ndarray:
    """Rule fixed in advance: enough trades, every half-year positive, rank by t-stat."""
    X = R[:, train]
    fin = np.isfinite(X)
    n = fin.sum(1)
    Xz = np.where(fin, X, 0.0)
    mean = Xz.sum(1) / np.maximum(n, 1)
    var = (np.where(fin, (X - mean[:, None]) ** 2, 0).sum(1)) / np.maximum(n - 1, 1)
    t = mean / np.sqrt(np.maximum(var, 1e-12)) * np.sqrt(n)
    ok = n >= MIN_TRAIN_TRADES
    for h in np.unique(hy[train]):
        m = hy[train] == h
        ok &= Xz[:, m].sum(1) > 0
    score = np.where(ok, t, -np.inf)
    return score


def walk_forward(R: np.ndarray, cs: list[tuple], days: pd.DatetimeIndex) -> None:
    hy = half_years(days)
    lines = []
    oos_top1, oos_top10 = np.full(len(days), np.nan), np.full(len(days), np.nan)
    picks = {}
    for y in TEST_YEARS:
        train = np.asarray(days.year < y)
        test = np.asarray(days.year == y)
        score = select(R, train, hy)
        order = np.argsort(-score)
        passing = int(np.isfinite(score).sum())
        top = [i for i in order[:10] if np.isfinite(score[i])]
        picks[y] = top
        if top:
            oos_top1[test] = R[top[0], test]
            sub = R[top][:, test]  # each combo gets 1/len(top) of the risk; no-trade days stay NaN
            oos_top10[test] = np.where(np.isfinite(sub).any(0), np.nansum(sub, 0) / len(top), np.nan)
        # does passing the consistency rule predict a positive next year?
        tz = np.where(np.isfinite(R[:, test]), R[:, test], 0).sum(1)
        pos_all = float((tz > 0).mean())
        pos_pass = float((tz[np.isfinite(score)] > 0).mean()) if passing else float("nan")
        lines.append(f"\n### Test year {y} (chosen on data before {y})\n")
        lines.append(f"- Combos passing the consistency rule on training data: {passing:,} of {len(cs):,}")
        lines.append(f"- Share positive in {y}: all combos {pos_all:.0%}, passing combos {pos_pass:.0%}")
        lines.append("\n| # | Combo | Train trades | Train R | Train t | " f"{y} trades | {y} R | {y} worst | {y} max DD |")
        lines.append("|---|---|---|---|---|---|---|---|---|")
        for rank, i in enumerate(top, 1):
            a, b = stats(R[i, train]), stats(R[i, test])
            lines.append(f"| {rank} | {describe(cs[i])} | {a['trades']} | {a['total']:+.1f} | {a['t']:.1f} | "
                         f"{b['trades']} | {b['total']:+.1f} | {b['worst']:+.2f} | {b['maxdd']:.1f} |")  # fmt: skip

    oos = np.asarray(days.year >= TEST_YEARS[0])
    head = [f"# Intraday option-selling search: walk-forward results ({SCENARIO} fills)\n",
            f"Slippage per leg per side: max({SLIP_MIN} pt, {SLIP_PCT:.2%} of price); costs x{COST_MULT}.\n",
            f"Data: {days[0].date()} to {days[-1].date()}, {len(days)} days with a nearest weekly expiry. "
            f"{len(cs):,} combinations. 1 R = 1% of capital (max loss of one trade).\n",
            "Out-of-sample = each year traded with the combo(s) chosen only from earlier years.\n",
            "| Portfolio | Years | Trades | Total R (= % of capital) | Win rate | Worst day R | Max drawdown R |",
            "|---|---|---|---|---|---|---|"]  # fmt: skip
    for label, r in (("Top 1 each year", oos_top1), ("Top 10 each year, equal weight", oos_top10)):
        s = stats(r[oos])
        yrs = " / ".join(f"{y}: {np.nansum(r[np.asarray(days.year == y)]):+.1f}" for y in TEST_YEARS)
        head.append(f"| {label} | {yrs} | {s['trades']} | {s['total']:+.1f} | {s['win']:.0%} | "
                    f"{s['worst']:+.2f} | {s['maxdd']:.1f} |")  # fmt: skip
    (OUT / f"results_{SCENARIO}.md").write_text("\n".join(head + lines) + "\n")
    print("\n".join(head))
    np.save(OUT / f"oos_top1_{SCENARIO}.npy", oos_top1)
    np.save(OUT / f"oos_top10_{SCENARIO}.npy", oos_top10)
    with open(OUT / f"picks_{SCENARIO}.json", "w") as f:
        json.dump({str(k): [int(i) for i in v] for k, v in picks.items()}, f)


if __name__ == "__main__":
    main()
