"""Pull Bank Nifty, Nifty and large-cap stock option + future bars out of raw NSE bhavcopies.

    uv run --project backend python strategies/multi_underlying/extract.py BHAV_ROOT OUT_DIR [YEAR ...]

BHAV_ROOT holds YEAR/YYYY-MM-DD.csv.zip from fintrade.services.bhavcopy_download.
Writes OUT_DIR/SYMBOL_YEAR.csv.gz in the same format as the Nifty option cache
(options within 15% of the near future and 45 days of expiry, plus all futures).
"""

from __future__ import annotations

import csv
import io
import sys
import zipfile
from datetime import date
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "strategies" / "nifty50_9_21_ema_cross_spread_cross_pilot" / "research"))

import option_sell as O  # noqa: E402
from fintrade.adapters.nse import bhavcopy_parser as P  # noqa: E402
from fintrade.core.bars import ContractKind  # noqa: E402
from fintrade.core.instruments import OptionContract  # noqa: E402

import os  # noqa: E402

SYMBOLS = os.environ.get("EXTRACT_SYMBOLS", "").split(",") if os.environ.get("EXTRACT_SYMBOLS") else ["NIFTY", "BANKNIFTY", "RELIANCE", "HDFCBANK", "ICICIBANK", "INFY", "TCS", "ITC", "HINDUNILVR", "BHARTIARTL"]
OLD = {"OPTIDX": ContractKind.OPTION, "OPTSTK": ContractKind.OPTION, "FUTIDX": ContractKind.FUTURE, "FUTSTK": ContractKind.FUTURE}
NEW = {"IDO": ContractKind.OPTION, "STO": ContractKind.OPTION, "IDF": ContractKind.FUTURE, "STF": ContractKind.FUTURE}


def parse(zp: Path) -> dict[str, list]:
    with zipfile.ZipFile(zp) as z:
        rows = csv.DictReader(io.StringIO(z.read(z.namelist()[0]).decode("utf-8-sig")), restval="")
        old = "INSTRUMENT" in (rows.fieldnames or [])
        kinds, kcol, scol, fn = (OLD, "INSTRUMENT", "SYMBOL", P._old_row) if old else (NEW, "FinInstrmTp", "TckrSymb", P._udiff_row)
        out: dict[str, list] = {s: [] for s in SYMBOLS}
        for r in rows:
            s = r[scol].strip()
            if s in out and r[kcol].strip() in kinds:
                out[s].append(fn(r, kinds[r[kcol].strip()]))
    return out


def main(root: Path, dest: Path, years: list[str]) -> None:
    dest.mkdir(parents=True, exist_ok=True)
    for ydir in sorted(p for p in root.iterdir() if p.is_dir() and (not years or p.name in years)):
        if all((dest / f"{s}_{ydir.name}.csv.gz").exists() for s in SYMBOLS):
            continue
        per: dict[str, dict] = {s: {} for s in SYMBOLS}
        for zp in sorted(ydir.glob("*.csv.zip")):
            day = date.fromisoformat(zp.name[:10])
            for s, bars in parse(zp).items():
                futs = sorted((b for b in bars if b.kind is ContractKind.FUTURE and b.expiry >= day), key=lambda b: b.expiry)
                if not futs:
                    continue
                f = float(futs[0].close)
                keep = [b for b in bars if b.kind is ContractKind.FUTURE or
                        ((b.expiry - day).days <= O.CACHE_DAYS and abs(float(b.strike) / f - 1) <= O.CACHE_BAND)]
                per[s][day] = {(OptionContract(b.symbol, b.expiry, b.strike, b.option_type) if b.strike is not None
                                else ("FUT", b.expiry)): b for b in keep}
        for s in SYMBOLS:
            O._write_cache(dest / f"{s}_{ydir.name}.csv.gz", per[s])
        print(ydir.name, "done", flush=True)


if __name__ == "__main__":
    main(Path(sys.argv[1]), Path(sys.argv[2]), sys.argv[3:])
