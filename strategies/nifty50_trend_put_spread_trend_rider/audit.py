"""Audit of the Trend Rider (Trend Put Spread) backtest: look-ahead, strikes, slippage, liquidity, price checks, luck.

    uv run --project backend python strategies/nifty50_trend_put_spread_trend_rider/audit.py
Output saved in audit_output.txt. See README "Audit".
"""
import sys, importlib.util, math
from decimal import Decimal
from pathlib import Path
H=Path("strategies/nifty50_trend_put_spread_trend_rider").resolve()
sys.path.insert(0,str(H.parent/"nifty50_9_21_ema_cross_spread_cross_pilot"/"research"))
import option_sell as O
sp=importlib.util.spec_from_file_location("tps",H/"signal.py"); A=importlib.util.module_from_spec(sp); sys.modules["tps"]=A; sp.loader.exec_module(A)
O.DISTANCE_PCT=Decimal("1"); O.HEDGE_POINTS=Decimal(200)
bars=A.ema_sig.load(); spot={b.day:b.c for b in bars}
# 1 look-ahead: decide() given all bars must equal decide() given only bars up to that day
rows=[]; busy=None; mism=0
for y in range(2019,2027):
  opts={}
  for yy in (y,y+1):
    O.YEAR=str(yy)
    try: opts.update(O.load_options())
    except FileNotFoundError: pass
  tr=sorted(opts)
  for day in [d for d in tr if d.year==y and d in spot]:
    d=A.decide(day,now=day,busy_until=busy,bars=bars)
    d2=A.decide(day,now=day,busy_until=busy,bars=[b for b in bars if b.day<=day])
    if d["action"]!=d2["action"]: mism+=1
    if not d["action"].startswith("ENTER"): continue
    b=O.build(day,opts[day],spot[day],True,1)
    if not b: continue
    t,_=b; x=t.position.expiry
    if x>tr[-1] or x not in spot: continue
    s,h=t.position.legs
    bs,bh=opts[day][s.contract],opts[day][h.contract]
    und=[bb.underlying for bb in opts[day].values() if bb.underlying]
    undx=[bb.underlying for bb in opts.get(x,{}).values() if bb.underlying]
    net=float(O.settle(t,spot[x]))*65/t.lot_size
    cr=float(t.entry_prices[s.contract]-t.entry_prices[h.contract])
    rows.append(dict(day=day,x=x,net=net,cr=cr,short=float(s.contract.strike),
      vol_s=bs.contracts_traded,vol_h=bh.contracts_traded,
      cl_s=float(bs.close),st_s=float(bs.settle),
      und=float(und[0]) if und else None,undx=float(undx[0]) if undx else None,
      sx=spot[x],s0=spot[day],dte=(x-day).days,target_ok=float(s.contract.strike)==A.ema_sig.round_down(spot[day]*0.99)))
    busy=x
  del opts
U=7500/65
print("1. look-ahead: decide() result changes if future bars removed:",mism,"days")
print("2. strike = script's round_down(close*0.99):",sum(r["target_ok"] for r in rows),"of",len(rows))
tot=sum(r["net"] for r in rows)*U
print(f"3. total Rs {tot:,.0f} on {len(rows)} trades")
for extra in (0.5,1,2):
  adj=sum(r["net"]-2*extra*65 for r in rows)*U
  print(f"   extra slippage {extra} pt per leg: total Rs {adj:,.0f} ({adj/8/5e6*100:+.1f}%/yr vs {tot/8/5e6*100:+.1f}%)")
cheap=[r for r in rows if r["cr"]<8]
print(f"4. trades with credit < 8 pts: {len(cheap)}; their total Rs {sum(r['net'] for r in cheap)*U:,.0f}")
vs=sorted(r["vol_s"] for r in rows); print("5. short-leg contracts traded that day: min",vs[0],"median",vs[len(vs)//2], " trades where 115 lots >5% of day volume:",sum(115>0.05*r["vol_s"] for r in rows))
diff=[abs(r["cl_s"]-r["st_s"])/max(r["st_s"],0.05) for r in rows if r["st_s"]>0]; print("6. short leg close vs settle differ >20%:",sum(v>0.2 for v in diff),"of",len(diff))
d1=[r["und"]-r["s0"] for r in rows if r["und"]]; dx=[r["undx"]-r["sx"] for r in rows if r["undx"]]
if d1: print(f"7. bhavcopy underlying - Yahoo close at entry: n={len(d1)} max abs {max(map(abs,d1)):.1f} pts; at expiry n={len(dx)} max abs {max(map(abs,dx)) if dx else 0:.1f}")
m=sorted(((r["sx"]-r["short"]),r["day"]) for r in rows)[:8]; print("8. closest expiries (Nifty at expiry minus short strike):",[(round(a),str(b)) for a,b in m])
n=len(rows); k=sum(r["net"]<0 for r in rows); z=1.96
p=k/n; c=(p+z*z/(2*n))/(1+z*z/n); w=z*math.sqrt(p*(1-p)/n+z*z/(4*n*n))/(1+z*z/n)
wins=[r["net"] for r in rows if r["net"]>0]; aw=sum(wins)/len(wins)*U
fl=(200-sum(r["cr"] for r in rows)/n)*7500
print(f"9. losses {k}/{n} = {p:.1%}, 95% range {c-w:.1%} to {c+w:.1%}; avg win Rs {aw:,.0f}, full loss ~Rs {fl:,.0f}; break-even loss rate if losses are full: {aw/(aw+fl):.1%}")
print("10. days to expiry at entry:",sorted({r['dte'] for r in rows}))
