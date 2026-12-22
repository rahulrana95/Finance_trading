"""Download BSE F&O UDiFF bhavcopies (available from Jan 2024) and write SENSEX caches in the option_sell format.

    uv run --project backend python strategies/index_search/bse.py RAW_DIR CACHE_DIR
"""
import csv, io, sys, time, urllib.request
from concurrent.futures import ThreadPoolExecutor
from datetime import date, timedelta
from pathlib import Path
ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "strategies/nifty50_9_21_ema_cross_spread_cross_pilot/research"))
import option_sell as O
from fintrade.adapters.nse import bhavcopy_parser as P
from fintrade.core.bars import ContractKind
from fintrade.core.instruments import OptionContract
KIND = {"IDO": ContractKind.OPTION, "IDF": ContractKind.FUTURE}
raw = Path(sys.argv[1]); dest = Path(sys.argv[2]); raw.mkdir(parents=True, exist_ok=True)

def fetch(d):
    p = raw / f"{d}.csv"
    if p.exists():
        return
    url = f"https://www.bseindia.com/download/BhavCopy/Derivative/BhavCopy_BSE_FO_0_0_0_{d:%Y%m%d}_F_0000.CSV"
    for k in range(3):
        try:
            req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0", "Referer": "https://www.bseindia.com/"})
            body = urllib.request.urlopen(req, timeout=30).read().decode("utf-8-sig", "replace")
            break
        except Exception:
            time.sleep(2 + 3 * k)
    else:
        return
    if not body.startswith("TradDt"):
        p.write_text("")  # holiday / no file
        return
    rows = [l for i, l in enumerate(body.splitlines()) if i == 0 or ",SENSEX," in l]
    p.write_text("\n".join(rows))

days = [date(2024, 1, 1) + timedelta(n) for n in range((date(2026, 12, 18) - date(2024, 1, 1)).days + 1)]
days = [d for d in days if d.weekday() < 5]
with ThreadPoolExecutor(6) as ex:
    list(ex.map(fetch, days))
per = {}
for d in days:
    p = raw / f"{d}.csv"
    if not p.exists() or not p.read_text():
        continue
    bars = [P._udiff_row(r, KIND[r["FinInstrmTp"]]) for r in csv.DictReader(io.StringIO(p.read_text()), restval="")
            if r["TckrSymb"] == "SENSEX" and r["FinInstrmTp"] in KIND]
    futs = sorted((b for b in bars if b.kind is ContractKind.FUTURE and b.expiry >= d), key=lambda b: b.expiry)
    ref = float(futs[0].close) if futs else next((float(b.underlying) for b in bars if b.underlying), None)
    if not ref:
        continue
    keep = [b for b in bars if b.kind is ContractKind.FUTURE or ((b.expiry - d).days <= O.CACHE_DAYS and abs(float(b.strike) / ref - 1) <= O.CACHE_BAND)]
    per.setdefault(d.year, {})[d] = {(OptionContract(b.symbol, b.expiry, b.strike, b.option_type) if b.strike is not None else ("FUT", b.expiry)): b for b in keep}
dest.mkdir(parents=True, exist_ok=True)
for y, v in per.items():
    O._write_cache(dest / f"SENSEX_{y}.csv.gz", v)
    print(y, len(v), "days", flush=True)
