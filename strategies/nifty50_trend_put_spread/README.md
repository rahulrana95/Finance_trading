# Nifty 50 Trend Put Spread

**Both signals, put side only. When Nifty's EMA 9 crosses above EMA 21, or the daily MACD
histogram closes green after red, and Nifty is above its 50-day average: sell a bull put
spread 1% below in the nearest weekly expiry, sized to the loss you accept.**

Stage: **Research, paper candidate.** It suggests trades and sends no orders. Before paper
trading, the owner must change AGENTS.md §1 in their own commit (see "Rule conflicts").

## Run it

After 15:30 IST on a trading day, from the repo root:

```bash
python3 strategies/nifty50_trend_put_spread/signal.py --risk 100000 --credit 20
```

| Option | Does |
|---|---|
| `--risk 100000` | The most you accept to lose on this one trade, in rupees (default 50,000) |
| `--credit 20` | The premium you will collect, in points, for exact sizing |
| `--offline` | Skip the download, use the cached data |
| `--day 2026-11-02` | Replay a past day |
| `--year 2025` | Every up signal in a year, and what the rules decided |

Each live run adds one line to `logs/signal_log.csv` (append-only, never edit it).

## Rules

1. **Signal** at the day's close: EMA 9/21 up cross, or MACD (12, 26, 9) histogram closes
   green after red. Both on one day is one trade; at most one trade per expiry.
2. **Only above the 50-day average.** Only the put side.
3. **Trade:** sell the put 1% below the close (rounded down to 50), buy the put 200 points
   lower, nearest weekly expiry, hold to expiry. The hedge is the stop.
4. **Size:** lots = risk ÷ ((200 − credit) × 65).
5. **No entry** on stale or missing data, or India VIX up more than 10% in 5 days.
6. Check Budget, RBI policy and election-result weeks yourself.

## Past record (2016–2026, rough)

Index prices with 2026's average premiums (21.6 points at 1%), so a guide only:

| | Value |
|---|---|
| Trades a year | about 9.5 (6 to 13) |
| Won | 97 of 104 (93%) |
| Per lot per year | about ₹8,500 |
| Worst year per lot | −₹1,036 (2022) |
| Worst trade per lot | about −₹11,700 (21 Aug 2025) |

| Lots | Average a year | Return on ₹50 L | Worst single trade |
|---|---|---|---|
| 4 | ₹34K | 0.7% | ₹46K |
| 20 | ₹1.7L | 3.4% | ₹2.3L |
| 60 | ₹5.1L | 10% | ₹7L |
| 117 | ₹10L | 20% | ₹13.6L |

The 50-day rule was picked from 10 checks after looking at the data, so part of its effect
may be luck. Details: [../portfolio_2026/](../portfolio_2026/). Not a guarantee.

## Rule conflicts (AGENTS.md §1, as written today)

- New entries need an expiry at least 6 days away. This setup uses 1 to 6.
- Short delta must be 0.12 or less. 1% away is about 0.2 to 0.3.
- Weekly loss limit ₹50K: sizes above about 4 lots can exceed it on one trade.

Only the owner can change these, in a commit they make. Then: paper first, 8 weeks.

## Folder

| Path | What |
|---|---|
| `signal.py` | The runnable setup (uses the two strategy folders' signal code and data) |
| `logs/signal_log.csv` | Every live run, append-only |
