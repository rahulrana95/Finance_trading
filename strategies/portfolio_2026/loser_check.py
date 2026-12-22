"""What did the losing put trades have in common? (EMA up cross + MACD green flip, 2016-2026)

Price only. A loser = expiry close more than 1% below the signal close (a put 1% below
finishes in the money); big = price went 2.5%+ against before expiry. Each check is shown
for 2016-2021 and 2022-2026 separately, so a pattern must hold in both halves.
The P&L part assumes 2026's average credits (21.6 points at 1%, 12.9 at 1.5%), 200-point
hedge, lot 65, about Rs 150 charges per lot. Rough guide only.

Run:  python3 strategies/portfolio_2026/loser_check.py
"""
from pathlib import Path
import csv, datetime as dt, sys, statistics as st
S=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(S/'nifty50_macd_flip_spread_green_flip'/'research')); sys.path.insert(0,str(S/'nifty50_9_21_ema_cross_spread_cross_pilot'/'research'))
from ema_cross import load, ema
from touch_check import expiry_on_or_after
bars=load(); c=[b.c for b in bars]; n=len(bars)
vix={dt.date.fromisoformat(r['day']):float(r['close']) for r in csv.DictReader(open(S/'nifty50_9_21_ema_cross_spread_cross_pilot'/'data'/'india_vix_daily.csv'))}
e9,e21=ema(c,9),ema(c,21); e12,e26=ema(c,12),ema(c,26)
line=[None if e26[i] is None else e12[i]-e26[i] for i in range(n)]; k=next(i for i,v in enumerate(line) if v is not None)
sig=[None]*k+ema(line[k:],9); hist=[None if sig[i] is None else line[i]-sig[i] for i in range(n)]
def stop_of(i):
    exp=expiry_on_or_after(bars[i].day+dt.timedelta(days=1)); s=max(j for j in range(n) if bars[j].day<=exp)
    while s<=i: exp=expiry_on_or_after(exp+dt.timedelta(days=1)); s=max(j for j in range(n) if bars[j].day<=exp)
    return s if exp<=bars[-1].day else None
seen={}
for i in range(201,n):
    if bars[i].day.year<2016: continue
    ema_up=e21[i-1] and e9[i]>e21[i] and e9[i-1]<=e21[i-1]
    macd_g=hist[i-1] is not None and hist[i-1]<0<hist[i]
    if not (ema_up or macd_g): continue
    s=stop_of(i)
    if s is None: continue
    d=bars[i].day; vd=[x for x in sorted(vix) if x<=d][-6:]
    sma200=sum(c[i-199:i+1])/200; sma50=sum(c[i-49:i+1])/50
    f=dict(vix=vix.get(d), vixchg=(vix[vd[-1]]/vix[vd[0]]-1)*100, above200=c[i]>sma200, above50=c[i]>sma50,
           rng=(bars[i].h-bars[i].l)/c[i]*100, ret5=(c[i]/c[i-5]-1)*100, ret20=(c[i]/c[i-20]-1)*100, dte=(bars[s].day-d).days,
           both=(e9[i]>e21[i]) and hist[i]>0, gapday=(bars[i].o/c[i-1]-1)*100)
    worst=(1-min(b.l for b in bars[i+1:s+1])/c[i])*100
    res=(c[s]/c[i]-1)*100
    seen[d]=dict(day=d,src=("EMA+" if ema_up else "")+("MACD" if macd_g else ""),worst=worst,res=res,lose=res<-1,big=worst>=2.5,**f)
rows=list(seen.values())
print(len(rows),"put signals; losers(expiry < -1%):",sum(r['lose'] for r in rows),"big moves (>=2.5% against):",sum(r['big'] for r in rows))
print("\nLosers:")
for r in rows:
    if r['lose'] or r['big']:
        print(f"{r['day']} {r['src']:9} res {r['res']:+.2f} worst {r['worst']:.2f} vix {r['vix'] or 0:5.1f} vixchg {r['vixchg']:+5.1f} >200 {r['above200']!s:5} >50 {r['above50']!s:5} rng {r['rng']:.2f} ret5 {r['ret5']:+.2f} ret20 {r['ret20']:+.2f} dte {r['dte']} both {r['both']}")
def rate(rs): return f"{len(rs):3} signals, losers {sum(r['lose'] for r in rs):2} ({sum(r['lose'] for r in rs)/max(len(rs),1):.0%}), big {sum(r['big'] for r in rs)}"
tests={"VIX>18":lambda r:(r['vix'] or 0)>18,"VIX up>10% 5d":lambda r:r['vixchg']>10,"below SMA200":lambda r:not r['above200'],"below SMA50":lambda r:not r['above50'],
 "range>1.5%":lambda r:r['rng']>1.5,"ret20<-3%":lambda r:r['ret20']<-3,"ret5<-2%":lambda r:r['ret5']<-2,"dte<=2":lambda r:r['dte']<=2,"not both agree":lambda r:not r['both'],"Feb":lambda r:r['day'].month==2}
for nm,fn in tests.items():
    for lab,pr in (("train 16-21",lambda r:r['day'].year<=2021),("test 22-26",lambda r:r['day'].year>=2022)):
        sub=[r for r in rows if pr(r)]
        print(f"{nm:16} {lab}: flagged {rate([r for r in sub if fn(r)])} | rest {rate([r for r in sub if not fn(r)])}")

print()
for r in rows:
    i=next(j for j in range(n) if bars[j].day==r['day']); entry=c[i]; end=entry*(1+r['res']/100)
    for dist,cr in ((1.0,21.6),(1.5,12.9)):
        K=entry*(1-dist/100); r[f'p{dist}']=(cr-max(0,min(200,K-end)))*65-150
for dist in (1.0,1.5):
    for nm,keep in (("all signals",lambda r:True),("only above SMA50",lambda r:r['above50'])):
        for lab,pr in (("2016-21",lambda r:r['day'].year<=2021),("2022-26",lambda r:r['day'].year>=2022),("all",lambda r:True)):
            sub=[r for r in rows if pr(r) and keep(r)]; p=[r[f'p{dist}'] for r in sub]
            yrs={}
            for r in sub: yrs[r['day'].year]=yrs.get(r['day'].year,0)+r[f'p{dist}']
            print(f"{dist}% {nm:17} {lab}: n={len(p):3} won={sum(x>0 for x in p):3} total/lot={sum(p):>8,.0f} worst={min(p):>8,.0f} losing yrs={sum(v<0 for v in yrs.values())}/{len(yrs)} worst yr={min(yrs.values()):>7,.0f}")
