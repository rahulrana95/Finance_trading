"""Re-run the breakout test for 20/50/100/250-day highs and 10/20/60-day holds (T4.35)."""
import sys; sys.path.insert(0, ".")
import pandas as pd, study as S
nifty = S.load("^NSEI")
rows=[]
for look in (20, 50, 100, 250):
    for hold in (10, 20, 60):
        S.LOOK, S.HOLD = look, hold
        fr=[]
        for s in S.NIFTY50:
            f=S.features(S.load(s), nifty); fr.append(f[["is_bo","hit","ret","excess","nifty_up"]])
        a=pd.concat(fr); a=a[(a.index>="2015-01-01") & a.ret.notna()]
        ev=a[a.is_bo]
        for per,sel in (("2015-20",lambda d:d[d.index<"2021"]),("2021-26",lambda d:d[d.index>="2021"])):
            e,b=sel(ev),sel(a); eu=e[e.nifty_up==1]
            rows.append([look,hold,per,len(e),round(100*e.hit.mean(),1),round(100*b.hit.mean(),1),round(100*e.excess.mean(),2),round(100*b.excess.mean(),2),round(100*eu.excess.mean(),2),round(S.tstat(e.excess-b.excess.mean()),2)])
print(pd.DataFrame(rows,columns=["high of N days","hold days","period","breakouts","follow%","random follow%","excess%","random excess%","excess% Nifty up","t vs random"]).to_markdown(index=False))
