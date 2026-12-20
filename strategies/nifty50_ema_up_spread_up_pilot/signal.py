"""Up Pilot (Nifty 50 EMA Up Spread): is it time to enter?

Swing Pilot's rules, put side only. From the repo root, after 15:30 IST:
    python3 strategies/nifty50_ema_up_spread_up_pilot/signal.py --units 7500 --credit 20
    python3 strategies/nifty50_ema_up_spread_up_pilot/signal.py --year 2025 --offline

THE RULES: EMA 9 crosses above EMA 21 and Nifty's close is above its close 20 trading days
earlier -> bull put spread: sell the put 1% below (rounded down to 50), buy the put 200
points lower, nearest weekly expiry, hold to expiry, one position at a time, no entry on
stale data. Down crosses are not traded. Check event weeks yourself.

Backtest (real NSE prices, 7,500 units on Rs 50 L): 2019 +9.6%, 2020 +15.2%, 2021 +15.3%,
2022 +2.3%, 2023 +0.0%, 2024 +15.1%, 2025 +10.6%, 2026 +14.3%; 30 trades, worst -Rs 5.5 L.
Chosen with hindsight; not a guarantee. Breaks AGENTS.md section 1 as written today:
owner's rule change and 8 weeks of paper first. It only suggests; it sends no orders.
"""

import importlib.util
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
_spec = importlib.util.spec_from_file_location("swing_pilot_signal", HERE.parent / "nifty50_ema_two_way_spread_swing_pilot" / "signal.py")
swing = sys.modules.get("swing_pilot_signal") or importlib.util.module_from_spec(_spec)
if "swing_pilot_signal" not in sys.modules:
    sys.modules["swing_pilot_signal"] = swing
    _spec.loader.exec_module(swing)

NAME = "Up Pilot (Nifty 50 EMA Up Spread)"
LOG = HERE / "logs" / "signal_log.csv"

if __name__ == "__main__":
    swing.main(calls=False, name=NAME, log_path=LOG)
