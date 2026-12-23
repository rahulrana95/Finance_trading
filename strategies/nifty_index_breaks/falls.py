"""How far does Nifty fall after a breakout or support break? Sets a safe put-strike distance.
(T4.37) Worst daily close below the signal day's close within the next 5, 10 and 15 trading days
(about 1, 2 and 3 weeks), 2008-2026, compared with every day. Run: python3 falls.py"""

from pathlib import Path

import numpy as np
import pandas as pd

HERE = Path(__file__).resolve().parent
LOOK, GAP = 20, 10


def main() -> str:
    df = pd.read_csv(HERE / "data" / "nifty.csv", parse_dates=["day"], index_col="day")
    df = df[(df.index >= "2008-06-01") & (df.index < pd.Timestamp.today().normalize())]
    c = df.close
    hi, lo = df.high.shift().rolling(LOOK).max(), df.low.shift().rolling(LOOK).min()
    up, dn = c > hi, c < lo
    up &= ~up.shift().rolling(GAP).max().fillna(0).astype(bool)
    dn &= ~dn.shift().rolling(GAP).max().fillna(0).astype(bool)
    rows = []
    for days, name in ((5, "1 week"), (10, "2 weeks"), (15, "3 weeks")):
        worst = pd.concat([c.shift(-k) for k in range(1, days + 1)], axis=1).min(axis=1) / c - 1
        worst = worst[c.shift(-days).notna()]
        for sig, mask in (("breakout", up), ("support break", dn), ("every day", pd.Series(True, index=c.index))):
            w = -100 * worst[mask.reindex(worst.index).fillna(False)]
            rows.append([name, sig, len(w), *(f"{np.percentile(w, q):.1f}" for q in (50, 90, 95, 99)), f"{w.max():.1f}",
                         f"{100 * (w > 3).mean():.0f}", f"{100 * (w > 5).mean():.0f}"])
    cols = ["window", "signal", "n", "median fall %", "90% of the time less than", "95%", "99%", "worst %",
            "fell > 3 %", "fell > 5 %"]
    lines = ["| " + " | ".join(cols) + " |", "|" + "---|" * len(cols)] + ["| " + " | ".join(map(str, r)) + " |" for r in rows]
    return "\n".join(lines)


if __name__ == "__main__":
    text = main()
    print(text)
