"""Daily return series from near-month stock futures (same contract day to day), for names Yahoo lacks."""
import csv, io, sys, zipfile
from datetime import date, datetime
from pathlib import Path
from concurrent.futures import ProcessPoolExecutor
SY = set(sys.argv[3].split(","))
def one(zp):
    z = zipfile.ZipFile(zp); body = z.read(z.namelist()[0]).decode("utf-8-sig", "replace"); out = {}
    for r in csv.DictReader(io.StringIO(body)):
        if r.get("INSTRUMENT", "").strip() == "FUTSTK" and r["SYMBOL"].strip() in SY:
            out[(r["SYMBOL"].strip(), datetime.strptime(r["EXPIRY_DT"], "%d-%b-%Y").date())] = float(r["CLOSE"])
        elif r.get("FinInstrmTp", "").strip() == "STF" and r["TckrSymb"].strip() in SY:
            out[(r["TckrSymb"].strip(), date.fromisoformat(r["XpryDt"]))] = float(r["ClsPric"])
    return date.fromisoformat(zp.name[:10]), out
zips = sorted(Path(sys.argv[1]).glob("*/*.csv.zip"))
with ProcessPoolExecutor(4) as ex: days = list(ex.map(one, zips, chunksize=20))
for s in SY:
    lvl, prev, rows = 100.0, None, []
    for d, out in days:
        mine = {e: c for (x, e), c in out.items() if x == s}
        if prev and mine:
            es = sorted(e for e in prev if e >= d and e in mine)
            if es:
                r = mine[es[0]] / prev[es[0]] - 1
                if abs(r) < 0.5: lvl *= 1 + r
        if mine: rows.append((d, lvl))
        prev = mine or prev if mine else None
    Path(sys.argv[2], f"{s}.csv").write_text("day,adj\n" + "".join(f"{d},{v:.4f}\n" for d, v in rows))
    print(s, len(rows), rows[0][0] if rows else None, rows[-1][0] if rows else None, f"{rows[-1][1]/100-1:+.0%}" if rows else "")
