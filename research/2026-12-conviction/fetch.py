"""Download daily prices (with dividends adjusted) for today's Nifty 500, Nifty itself, and a
hand-made list of companies that collapsed or left the index (to measure survivorship bias).
Usage: python3 fetch.py DATA_DIR"""
import json, os, sys, time, urllib.parse, urllib.request
OUT = sys.argv[1]; os.makedirs(OUT, exist_ok=True)
HERE = os.path.dirname(os.path.abspath(__file__))
seed = json.load(open(os.path.join(HERE, "../../v2/backend/src/steady/seeds/nifty500.json")))
# Companies that were large enough for the Nifty 500 at some point and then collapsed, were
# delisted or left after a long fall. Hand-made, so it is a sample, not the full list.
FAILED = """DHFL JETAIRWAYS RCOM RELCAPITAL FRETAIL FEL FCONSUMER FLFL SINTEX VIDEOIND JPASSOCIAT JPPOWER
GITANJALI PCJEWELLER VAKRANGEE MANPASAND COX&KINGS EDUCOMP BHUSANSTL LITL UNITECH ALOKINDS ROLTA
COFFEEDAY EROSMEDIA DBREALTY RELINFRA RPOWER KWALITY OPTOCIRCUI ILFSTRANS ILFSENGG GTLINFRA HDIL
AMTEKAUTO BALLARPUR SREINFRA GVKPIL IVRCLINFRA PUNJLLOYD ABGSHIP MCLEODRUSS 8KMILES TALWALKARS
MONNETISPA SKUMARSYNF JISLJALEQS SUZLON GMRINFRA RAJESHEXPO RCF DISHTV INFIBEAM""".split()
def get(sym, name):
    f = os.path.join(OUT, name + ".json")
    if os.path.exists(f) and os.path.getsize(f) > 2000: return True
    url = "https://query1.finance.yahoo.com/v8/finance/chart/%s?period1=1325376000&period2=1800000000&interval=1d&events=div,split" % urllib.parse.quote(sym)
    for a in range(3):
        try:
            j = json.loads(urllib.request.urlopen(urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"}), timeout=30).read())
            if j["chart"]["result"]: json.dump(j["chart"]["result"][0], open(f, "w")); return True
            return False
        except Exception:
            time.sleep(2 + 3 * a)
    return False
ok = get("^NSEI", "_NIFTY")
miss = [r["symbol"] for r in seed if not get(r["symbol"] + ".NS", r["symbol"])]
failed_ok = [s for s in FAILED if s not in {r["symbol"] for r in seed} and get(s + ".NS", "X_" + s)]
json.dump({"failed_found": failed_ok}, open(os.path.join(OUT, "_meta.json"), "w"))
print("nifty", ok, "| n500 missing", len(miss), miss[:10], "| failed found", len(failed_ok), "of", len(FAILED))
