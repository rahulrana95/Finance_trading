"""Check Up Pilot: Swing Pilot's backtest with the call side off.

    uv run --project backend python strategies/nifty50_ema_up_spread_up_pilot/backtest.py [--trades]
"""

import importlib.util
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
_spec = importlib.util.spec_from_file_location("swing_pilot_backtest", HERE.parent / "nifty50_ema_two_way_spread_swing_pilot" / "backtest.py")
bt = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(bt)

if __name__ == "__main__":
    bt.main(calls=False, name="Up Pilot (Nifty 50 EMA Up Spread)")
