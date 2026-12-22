import csv, io, sys, zipfile
from collections import defaultdict
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
root = Path(sys.argv[1])
def one(zp):
    t = zipfile.ZipFile(zp); body = t.read(t.namelist()[0]).decode("utf-8-sig", "replace")
    out = defaultdict(float)
    for r in csv.DictReader(io.StringIO(body)):
        if r.get("INSTRUMENT", "").strip() == "FUTSTK":
            out[r["SYMBOL"].strip()] += float(r["VAL_INLAKH"] or 0) * 1e5
        elif r.get("FinInstrmTp", "").strip() == "STF":
            out[r["TckrSymb"].strip()] += float(r["TtlTrfVal"] or 0)
    return zp.name[:7], out
zips = sorted(root.glob("*/*.csv.zip"))
month = defaultdict(lambda: defaultdict(float))
with ProcessPoolExecutor(4) as ex:
    for m, d in ex.map(one, zips, chunksize=20):
        for s, v in d.items(): month[m][s] += v
with open(sys.argv[2], "w") as f:
    f.write("month,symbol,turnover\n")
    for m in sorted(month):
        for s, v in month[m].items(): f.write(f"{m},{s},{v:.0f}\n")
print(len(month), "months", len({s for m in month for s in month[m]}), "symbols")
