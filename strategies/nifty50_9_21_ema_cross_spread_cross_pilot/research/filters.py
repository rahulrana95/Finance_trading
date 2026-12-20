"""Option B (cross -> next weekly expiry): which indicators, known at the cross day's close,
warn of a move of more than BAD_PCT against the cross? And how often is the expiry close
on the cross's side (what an ATM credit spread needs)?

Run:  python3 filters.py        writes ../results/filters.md

No look-ahead: every feature uses bars up to and including the cross day only.
Rules are chosen on TRAIN years and then checked, unchanged, on TEST years.
Small sample (about 100 crosses): treat every number as a hint, not as odds.
"""
from __future__ import annotations

import csv
import statistics as st
from dataclasses import dataclass, field
from pathlib import Path

from ema_cross import ema, load
from touch_check import Study

HERE = Path(__file__).parent
DATA, RESULTS = HERE.parent / "data", HERE.parent / "results"
BAD_PCT = 1.0
TRAIN, TEST = range(2016, 2022), range(2022, 2027)


def wilder(values: list[float], n: int) -> list[float | None]:
    out: list[float | None] = [None] * len(values)
    if len(values) <= n:
        return out
    prev = sum(values[1 : n + 1]) / n
    out[n] = prev
    for i in range(n + 1, len(values)):
        prev = (prev * (n - 1) + values[i]) / n
        out[i] = prev
    return out


@dataclass
class Row:
    day: object
    year: int
    up: bool
    worst: float  # move against, positive number, %
    favour: float  # expiry close vs cross close, + = cross side, %
    f: dict[str, float] = field(default_factory=dict)

    @property
    def bad(self) -> bool:
        return self.worst > BAD_PCT


def build() -> list[Row]:
    bars = load()
    s = Study(bars, BAD_PCT)
    c = [b.c for b in bars]
    vix = {r["day"]: float(r["close"]) for r in csv.DictReader(open(DATA / "india_vix_daily.csv"))}
    e9, e21, e12, e26 = ema(c, 9), ema(c, 21), ema(c, 12), ema(c, 26)
    macd = [None if e26[i] is None else e12[i] - e26[i] for i in range(len(c))]
    sig_src = [m for m in macd if m is not None]
    sig = [None] * (len(c) - len(sig_src)) + ema(sig_src, 9)
    sma200 = [None if i < 199 else sum(c[i - 199 : i + 1]) / 200 for i in range(len(c))]
    ch = [0.0] + [c[i] - c[i - 1] for i in range(1, len(c))]
    gain, loss = wilder([max(x, 0) for x in ch], 14), wilder([max(-x, 0) for x in ch], 14)
    rsi = [None if g is None else 100 - 100 / (1 + g / l) if l else 100.0 for g, l in zip(gain, loss)]
    tr = [bars[0].h - bars[0].l] + [max(bars[i].h - bars[i].l, abs(bars[i].h - c[i - 1]), abs(bars[i].l - c[i - 1])) for i in range(1, len(c))]
    up_dm = [0.0] + [max(bars[i].h - bars[i - 1].h, 0) if bars[i].h - bars[i - 1].h > bars[i - 1].l - bars[i].l else 0.0 for i in range(1, len(c))]
    dn_dm = [0.0] + [max(bars[i - 1].l - bars[i].l, 0) if bars[i - 1].l - bars[i].l > bars[i].h - bars[i - 1].h else 0.0 for i in range(1, len(c))]
    atr, pdm, ndm = wilder(tr, 14), wilder(up_dm, 14), wilder(dn_dm, 14)
    dx = [None if a is None or not a else 100 * abs(p - m) / (p + m) if (p + m) else 0.0 for a, p, m in zip(atr, pdm, ndm)]
    adx_src = [x for x in dx if x is not None]
    adx = [None] * (len(c) - len(adx_src)) + wilder(adx_src, 14)
    rows = []
    for i in s.crosses:
        d = bars[i].day
        if d.year < TRAIN.start:
            continue
        stop = s.expiry_after(i, 1)
        if stop is None:
            continue
        up = bool(s.up[i])
        w = s.week(i, i, stop, "expiry")
        sign = 1 if up else -1
        r = Row(d, d.year, up, abs(w.worst), sign * (c[stop] / c[i] - 1) * 100)
        prev_vix = [vix[k] for k in sorted(vix) if k <= d.isoformat()][-6:]
        r.f = {
            "India VIX": prev_vix[-1],
            "VIX change 5 days %": (prev_vix[-1] / prev_vix[0] - 1) * 100,
            "RSI 14 (cross side)": rsi[i] if up else 100 - rsi[i],
            "ADX 14": adx[i],
            "ATR 14 % of price": atr[i] / c[i] * 100,
            "Cross-day range %": (bars[i].h - bars[i].l) / c[i] * 100,
            "Cross-day body % (cross side)": sign * (c[i] - bars[i].o) / bars[i].o * 100,
            "Close vs EMA21 % (cross side)": sign * (c[i] / e21[i] - 1) * 100,
            "5-day move % (cross side)": sign * (c[i] / c[i - 5] - 1) * 100,
            "MACD line (cross side)": sign * macd[i] / c[i] * 100,
            "MACD histogram (cross side)": sign * (macd[i] - sig[i]) / c[i] * 100,
            "Close vs SMA200 % (cross side)": sign * (c[i] / sma200[i] - 1) * 100,
            "Trading days to expiry": stop - i,
            "Up cross (1) / down (0)": 1.0 if up else 0.0,
        }
        rows.append(r)
    return rows


def stats(rows: list[Row]) -> str:
    if not rows:
        return "none"
    bad = sum(r.bad for r in rows)
    win = sum(r.favour > 0 for r in rows)
    return f"{len(rows)} crosses, >{BAD_PCT:g}% against {bad} ({bad / len(rows):.0%}), worst {max(r.worst for r in rows):.2f}%, expiry close on cross side {win} ({win / len(rows):.0%})"


def rules(train: list[Row]):
    """Single-feature rules 'keep if feature <= q' or '>= q', q = train quantiles."""
    out = []
    for name in train[0].f:
        vals = sorted(r.f[name] for r in train)
        for q in (0.3, 0.4, 0.5, 0.6, 0.7):
            cut = vals[int(q * (len(vals) - 1))]
            for keep_low in (True, False):
                kept = [r for r in train if (r.f[name] <= cut if keep_low else r.f[name] >= cut)]
                if len(kept) < 0.4 * len(train):
                    continue
                out.append((sum(r.bad for r in kept) / len(kept), -len(kept), name, keep_low, cut))
    return sorted(out)


def main() -> None:
    rows = build()
    train = [r for r in rows if r.year in TRAIN]
    test = [r for r in rows if r.year in TEST]
    o = [f"# Option B: warning signs for a move of more than {BAD_PCT:g}% against, and ATM direction\n",
         f"Crosses {TRAIN.start} to {TEST.stop - 1}, from the cross close to the next weekly expiry. Rules picked on {TRAIN.start}–{TRAIN.stop - 1} (train), then checked unchanged on {TEST.start}–{TEST.stop - 1} (test).\n",
         "## Baseline (no filter)\n", f"- All: {stats(rows)}", f"- Train: {stats(train)}", f"- Test: {stats(test)}", "",
         f"## Each indicator: average in good crosses vs crosses that went more than {BAD_PCT:g}% against (all years)\n",
         "| Indicator | Good crosses | Bad crosses |", "|---|---|---|"]
    for name in rows[0].f:
        g = [r.f[name] for r in rows if not r.bad]
        b = [r.f[name] for r in rows if r.bad]
        o.append(f"| {name} | {st.mean(g):.2f} | {st.mean(b):.2f} |")
    o += ["", "## Best single-indicator rules on train, checked on test\n", "| Rule | Train | Test |", "|---|---|---|"]
    seen = set()
    for _, _, name, low, cut in rules(train):
        if name in seen:
            continue
        seen.add(name)
        keep = (lambda r, n=name, c=cut, l=low: r.f[n] <= c if l else r.f[n] >= c)
        o.append(f"| keep if {name} {'≤' if low else '≥'} {cut:.2f} | {stats([r for r in train if keep(r)])} | {stats([r for r in test if keep(r)])} |")
        if len(seen) == 8:
            break
    o += ["", "## Direction at expiry, by year (what an ATM credit spread needs)\n", "| Year | Crosses | Expiry close on cross side | Average move at expiry (cross side) |", "|---|---|---|---|"]
    for y in range(TRAIN.start, TEST.stop):
        ys = [r for r in rows if r.year == y]
        if ys:
            win = sum(r.favour > 0 for r in ys)
            o.append(f"| {y} | {len(ys)} | {win} ({win / len(ys):.0%}) | {st.mean(r.favour for r in ys):+.2f}% |")
    win = sum(r.favour > 0 for r in rows)
    o.append(f"| **All** | {len(rows)} | **{win} ({win / len(rows):.0%})** | {st.mean(r.favour for r in rows):+.2f}% |")
    o += ["", "## Simple combinations (fixed by reasoning, not fitted), train vs test\n", "| Rule | Train | Test |", "|---|---|---|"]
    up = lambda r: r.up  # noqa: E731
    trend = lambda r: r.f["Close vs SMA200 % (cross side)"] > 0  # noqa: E731
    near = lambda r: r.f["Trading days to expiry"] <= 2  # noqa: E731
    calm = lambda r: r.f["VIX change 5 days %"] <= 0  # noqa: E731
    combos = {
        "Up crosses only": up,
        "Up cross, Nifty above its 200-day average": lambda r: up(r) and trend(r),
        "Up cross, expiry within 2 trading days": lambda r: up(r) and near(r),
        "Up cross, VIX not higher than 5 days ago": lambda r: up(r) and calm(r),
        "Down cross, Nifty below its 200-day average": lambda r: not up(r) and trend(r),
    }
    for name, keep in combos.items():
        o.append(f"| {name} | {stats([r for r in train if keep(r)])} | {stats([r for r in test if keep(r)])} |")
    (RESULTS / "filters.md").write_text("\n".join(o) + "\n")
    print("\n".join(o))


if __name__ == "__main__":
    main()
