"""Search simple signal combos for 1%-away credit spreads on five Indian indices, on real option prices.

    uv run --project backend python strategies/index_search/search.py CACHE_DIR [CACHE_DIR ...] [--check]

CACHE_DIR holds SYMBOL_YEAR.csv.gz files from strategies/multi_underlying/extract.py (NSE)
and from bse.py-style SENSEX files (BSE UDiFF bhavcopies, same columns). Nothing here
sends orders: it is research for the owner.

What is tried (every combination, on every index):

  signal   ema      EMA 9 crosses EMA 21
           macd     MACD 12/26/9 histogram changes sign
           rsi      RSI 14 crosses 50
           sma50    close crosses its 50-day average
           brk20    close breaks the highest (up) / lowest (down) close of the past 20 days
           ema|macd     either of the first two (Trend Rider's signal)
           ema|macd|rsi either of the first three
  side     up       up signal -> sell a put spread below the market
           down     down signal -> sell a call spread above the market
           both     both of the above
  filter   none, ret20 (close above / below the close 20 days ago), sma50 (close above / below
           the 50-day average); the side decides which way the filter must point
  distance short strike 0.5, 1, 1.5 or 2% away from the close

The trade is always the same: nearest expiry, short strike the first traded strike at least
`distance` away, hedge the next traded strike at least 0.85% further out (200 points on
Nifty), entered at that day's close, held to expiry and settled at intrinsic, one position
at a time, NSE costs and bid/ask spread included (option_sell.build / settle). Each trade has
the same notional as 7,500 Nifty units that day; returns are on Rs 50 L.

--check runs the Trend Rider combo on Nifty (ema|macd, up, ret20, 1%, 200 points) and must
print the backtest.py numbers (71 trades, +20.2 +43.0 +27.9 +6.4 +4.7 +33.4 +29.2 +16.7).

Read the results with care: picking the best of 252 combos on the same data that scores
them is hindsight. The walk-forward table at the end picks each year's combo using only the
years before it, which is the honest number.
"""

from __future__ import annotations

import csv
import datetime as dt
import importlib.util
import itertools
import sys
from decimal import Decimal
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
HERE = Path(__file__).resolve().parent
_spec = importlib.util.spec_from_file_location("multi_run", ROOT / "strategies" / "multi_underlying" / "run.py")
R = importlib.util.module_from_spec(_spec)
sys.modules["multi_run"] = R
_spec.loader.exec_module(R)
O = R.O
from fintrade.core.errors import DataError  # noqa: E402

ema = R.algo.ema_sig.ema
macd = R.algo.macd_sig.macd

R.YAHOO_FILES.update({"FINNIFTY": HERE / "data" / "finnifty_daily.csv", "SENSEX": HERE / "data" / "sensex_daily.csv"})
INDICES = ["NIFTY", "BANKNIFTY", "FINNIFTY", "MIDCPNIFTY", "SENSEX"]  # Midcap Select: NSE's figure / parity (no Yahoo history)
SIGNALS = ["ema", "macd", "rsi", "sma50", "brk20", "ema|macd", "ema|macd|rsi"]
SIDES = ["up", "down", "both"]
FILTERS = ["none", "ret20", "sma50"]
DISTANCES = [0.5, 1.0, 1.5, 2.0]
WIDTH_PCT = 0.85
CAPITAL = R.CAPITAL
WARMUP = 60


def rsi(c: list[float], n: int = 14) -> list[float | None]:
    """Wilder's RSI."""
    out: list[float | None] = [None] * len(c)
    if len(c) <= n:
        return out
    gains = [max(c[i] - c[i - 1], 0) for i in range(1, len(c))]
    losses = [max(c[i - 1] - c[i], 0) for i in range(1, len(c))]
    g, lo = sum(gains[:n]) / n, sum(losses[:n]) / n
    for i in range(n, len(c)):
        if i > n:
            g = (g * (n - 1) + gains[i - 1]) / n
            lo = (lo * (n - 1) + losses[i - 1]) / n
        out[i] = 100.0 if lo == 0 else 100 - 100 / (1 + g / lo)
    return out


def sma(c: list[float], n: int) -> list[float | None]:
    return [None if i + 1 < n else sum(c[i + 1 - n:i + 1]) / n for i in range(len(c))]


def events(c: list[float]) -> list[dict]:
    """For each day: which signals fired up / down, and which filters point up / down. Uses closes up to that day only."""
    e9, e21 = ema(c, 9), ema(c, 21)
    _, _, _, h = macd(c)
    r = rsi(c)
    s50 = sma(c, 50)
    out = []
    for i in range(len(c)):
        if i < WARMUP:
            out.append({})
            continue
        up = {
            "ema": e9[i] > e21[i] and e9[i - 1] <= e21[i - 1],
            "macd": h[i - 1] < 0 < h[i],  # same test as Trend Rider
            "rsi": r[i] > 50 >= r[i - 1],
            "sma50": c[i] > s50[i] and c[i - 1] <= s50[i - 1],
            "brk20": c[i] > max(c[i - 20:i]),
        }
        dn = {
            "ema": e9[i] < e21[i] and e9[i - 1] >= e21[i - 1],
            "macd": h[i - 1] > 0 > h[i],
            "rsi": r[i] < 50 <= r[i - 1],
            "sma50": c[i] < s50[i] and c[i - 1] >= s50[i - 1],
            "brk20": c[i] < min(c[i - 20:i]),
        }
        for d in (up, dn):
            d["ema|macd"] = d["ema"] or d["macd"]
            d["ema|macd|rsi"] = d["ema|macd"] or d["rsi"]
        filt = {
            "up": {"none": True, "ret20": c[i] > c[i - 20], "sma50": c[i] > s50[i]},
            "down": {"none": True, "ret20": c[i] < c[i - 20], "sma50": c[i] < s50[i]},
        }
        out.append({"up": up, "down": dn, "filt": filt})
    return out


class Index:
    def __init__(self, caches: list[Path], sym: str, nifty_spot: dict, fixed_points: float | None = None):
        self.sym = sym
        self.opts, self.spot = {}, {}
        for cache in caches:
            if any((cache / f"{sym}_{y}.csv.gz").exists() for y in R.YEARS):
                o, s = R.load(cache, sym)
                self.opts.update(o)
                self.spot.update(s)
        series = R.adjusted(self.spot)
        self.days = [b.day for b in series]
        self.ev = events([b.c for b in series])
        self.nifty = nifty_spot
        self.fixed = fixed_points
        self.memo: dict = {}
        self.years = sorted({d.year for d in self.days if d in self.opts and self.ev[self.days.index(d)]})

    def trade(self, day: dt.date, up: bool, dist: float) -> dict | None:
        key = (day, up, dist)
        if key not in self.memo:
            self.memo[key] = self._trade(day, up, dist)
        return self.memo[key]

    def _trade(self, day, up, dist):
        if day not in self.opts:
            return None
        s = self.spot[day]
        O.DISTANCE_PCT = Decimal(str(dist))
        O.HEDGE_POINTS = Decimal(str(self.fixed or round(s * WIDTH_PCT / 100, 2)))
        try:
            built = O.build(day, self.opts[day], s, up, 1)
        except DataError:  # impossible quotes in the file (credit above the width): skip the day
            return None
        if not built:
            return None
        trade, width = built
        exp = trade.position.expiry
        if exp not in self.spot:
            return None
        legs = trade.position.legs
        credit = float(trade.entry_prices[legs[0].contract] - trade.entry_prices[legs[1].contract])
        if not 0 < credit < float(width):
            return None
        units = R.NIFTY_UNITS * self.nifty.get(day, s) / s
        net = O.settle(trade, self.spot[exp])
        return {"day": day, "exp": exp, "side": "put" if up else "call", "short": float(legs[0].contract.strike),
                "hedge": float(legs[1].contract.strike), "credit": credit, "rupees": float(net) / trade.lot_size * units}

    def run(self, signal: str, side: str, filt: str, dist: float) -> list[dict]:
        rows, busy = [], None
        for i, day in enumerate(self.days):
            e = self.ev[i]
            if not e or (busy is not None and day < busy):
                continue
            for s in (("up", "down") if side == "both" else (side,)):
                if e[s][signal] and e["filt"][s][filt]:
                    t = self.trade(day, s == "up", dist)
                    if t:
                        rows.append(t)
                        busy = t["exp"]
                    break
        return rows


def score(rows: list[dict], years: list[int]) -> dict:
    by = {y: sum(r["rupees"] for r in rows if r["day"].year == y) / CAPITAL * 100 for y in years}
    vals = list(by.values())
    return {"years": by, "avg": sum(vals) / len(vals) if vals else 0, "min": min(vals) if vals else 0,
            "losing": sum(v < 0 for v in vals), "n": len(rows), "won": sum(r["rupees"] > 0 for r in rows),
            "worst": min((r["rupees"] for r in rows), default=0)}


def check(caches: list[Path]) -> None:
    nifty = Index(caches, "NIFTY", {}, fixed_points=200)
    nifty.nifty = nifty.spot
    rows = nifty.run("ema|macd", "up", "ret20", 1.0)
    sc = score(rows, list(range(2019, 2027)))
    print("Trend Rider via search.py:", " ".join(f"{y} {v:+.1f}" for y, v in sc["years"].items()), f"({sc['n']} trades, {sc['won']} won)")
    print("backtest.py:               2019 +20.2 2020 +43.0 2021 +27.9 2022 +6.4 2023 +4.7 2024 +33.4 2025 +29.2 2026 +16.7 (71 trades, 68 won)")


def walk_forward(results: dict, years: list[int], min_trades_per_year: float) -> list[tuple]:
    """Each test year: the combo with the best average over all earlier years (at least 2, none losing), then its result that year."""
    out = []
    for y in years[2:]:
        past = years[:years.index(y)]
        best, best_avg = None, None
        for combo, (sc, _) in results.items():
            pv = [sc["years"][p] for p in past]
            n_past = sum(1 for r in results[combo][1] if r["day"].year in past)
            if min(pv) < 0 or n_past < min_trades_per_year * len(past):
                continue
            a = sum(pv) / len(pv)
            if best_avg is None or a > best_avg:
                best, best_avg = combo, a
        if best:
            out.append((y, best, best_avg, results[best][0]["years"][y]))
    return out


def main() -> None:
    args = [a for a in sys.argv[1:] if not a.startswith("--")]
    caches = [Path(a) for a in args]
    if "--check" in sys.argv:
        check(caches)
        return
    nifty_spot = Index(caches, "NIFTY", {}, fixed_points=200).spot
    rows_out = []
    for sym in INDICES:
        ix = Index(caches, sym, nifty_spot, fixed_points=200 if sym == "NIFTY" else None)
        years = ix.years
        results = {}
        for combo in itertools.product(SIGNALS, SIDES, FILTERS, DISTANCES):
            rows = ix.run(*combo)
            results[combo] = (score(rows, years), rows)
            sc = results[combo][0]
            rows_out.append({"index": sym, "signal": combo[0], "side": combo[1], "filter": combo[2], "distance": combo[3],
                             **{str(y): round(v, 1) for y, v in sc["years"].items()}, "avg": round(sc["avg"], 1),
                             "losing_years": sc["losing"], "trades": sc["n"], "won": sc["won"], "worst_trade": round(sc["worst"])})
        print(f"\n=== {sym}: {years[0]}-{years[-1]} ({len(years)} years), {len(results)} combos ===")
        ok = [(c, s) for c, (s, _) in results.items() if s["losing"] == 0 and s["n"] >= 2 * len(years)]
        ok.sort(key=lambda x: -x[1]["avg"])
        print(f"{len(ok)} combos with no losing year and at least 2 trades a year. Best 10 by average:")
        print(f"{'signal':<13}{'side':<5}{'filter':<7}{'dist':>5} | " + " ".join(f"{y:>6}" for y in years) + " |    avg | trades won | worst trade")
        for c, s in ok[:10]:
            print(f"{c[0]:<13}{c[1]:<5}{c[2]:<7}{c[3]:>4}% | " + " ".join(f"{v:+6.1f}" for v in s["years"].values())
                  + f" | {s['avg']:+5.1f}% | {s['n']:>5} {s['won']:>3} | Rs {s['worst']:,.0f}")
        tr = results[("ema|macd", "up", "ret20", 1.0)][0]
        print(f"Trend Rider combo here: " + " ".join(f"{v:+.1f}" for v in tr["years"].values()) + f" | avg {tr['avg']:+.1f}% | {tr['n']} trades | worst Rs {tr['worst']:,.0f}")
        wf = walk_forward(results, years, 2)
        if wf:
            print("Walk-forward (combo chosen on earlier years only):")
            for y, c, pa, v in wf:
                print(f"  {y}: {'/'.join(map(str, c))} (past avg {pa:+.1f}%) -> {v:+.1f}%")
            print(f"  walk-forward average {sum(v for *_, v in wf) / len(wf):+.1f}% a year over {len(wf)} years")
        else:
            print("Walk-forward: too few years")
    out = HERE / "results.csv"
    keys = sorted({k for r in rows_out for k in r}, key=lambda k: (k[0].isdigit(), k))
    head = ["index", "signal", "side", "filter", "distance"] + sorted(k for k in keys if k.isdigit()) + ["avg", "losing_years", "trades", "won", "worst_trade"]
    with open(out, "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=head)
        w.writeheader()
        w.writerows(rows_out)


if __name__ == "__main__":
    main()
