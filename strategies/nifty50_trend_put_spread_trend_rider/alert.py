"""Trend Rider pre-close alert: email + WhatsApp, 15:00-15:30 IST, every 5 minutes.

    python3 strategies/nifty50_trend_put_spread_trend_rider/alert.py            send if due
    python3 strategies/nifty50_trend_put_spread_trend_rider/alert.py --dry-run  print, send nothing
    python3 strategies/nifty50_trend_put_spread_trend_rider/alert.py --force    ignore the time window

It takes Nifty's live price (Yahoo), treats it as today's close and runs Trend Rider's own
decide(). It only suggests; it sends no orders, and it does not write the signal log (a
15:05 "maybe" must never count as a trade). It cannot see your positions: "one position
at a time" is yours to check.

When it messages (no state is kept between runs):
  15:00          always: today's status (ENTER likely, or NO ENTRY and the levels to watch)
  15:05 - 15:25  only while the live price gives ENTER (the order, refreshed every 5 minutes)
  15:30          always: the status at the close
Nothing outside 15:00-15:30 IST on a trading day, nothing on holidays. If the price is more
than 5 minutes old it says so and gives no signal (AGENTS.md section 2: fail closed).

Settings, from environment variables (never commit them; see .env.example):
  ALERT_EMAIL_TO, ALERT_EMAIL_FROM                    email addresses
  RESEND_API_KEY or SENDGRID_API_KEY                  email service key (Resend is tried first)
  TWILIO_ACCOUNT_SID, TWILIO_AUTH_TOKEN               Twilio account
  TWILIO_WHATSAPP_FROM, ALERT_WHATSAPP_TO             e.g. whatsapp:+14155238886, whatsapp:+91...
  ALERT_UNITS (default 7500)                          size shown in the message
Missing settings for a channel just skip that channel.
"""

from __future__ import annotations

import argparse
import base64
import datetime as dt
import importlib.util
import json
import os
import sys
import urllib.parse
import urllib.request
from collections import namedtuple
from pathlib import Path

HERE = Path(__file__).resolve().parent
_spec = importlib.util.spec_from_file_location("trend_rider_signal", HERE / "signal.py")
algo = importlib.util.module_from_spec(_spec)
sys.modules["trend_rider_signal"] = algo
_spec.loader.exec_module(algo)

IST = algo.IST
YAHOO = "https://query1.finance.yahoo.com/v8/finance/chart/%5ENSEI?interval=1d&range=5y"
START, END = dt.time(15, 0), dt.time(15, 30)
MAX_AGE = dt.timedelta(minutes=5)
Bar = namedtuple("Bar", "day c")


def fetch() -> tuple[list, float, dt.datetime]:
    """Daily closes for 5 years with today's live price as the last bar, plus the price's time."""
    req = urllib.request.Request(YAHOO, headers={"User-Agent": "Mozilla/5.0"})
    with urllib.request.urlopen(req, timeout=30) as resp:  # noqa: S310 (fixed https host)
        res = json.load(resp)["chart"]["result"][0]
    meta = res["meta"]
    closes = res["indicators"]["quote"][0]["close"]
    bars = {}
    for t, c in zip(res["timestamp"], closes):
        if c is not None:
            bars[dt.datetime.fromtimestamp(t, IST).date()] = c
    price = float(meta["regularMarketPrice"])
    when = dt.datetime.fromtimestamp(meta["regularMarketTime"], IST)
    bars[when.date()] = price
    return [Bar(d, bars[d]) for d in sorted(bars)], price, when


def due(now: dt.datetime, enter: bool) -> bool:
    t = now.time().replace(second=0, microsecond=0)
    if t < START or t > END:
        return False
    return t <= dt.time(15, 2) or t >= dt.time(15, 28) or enter


def message(d: dict, price: float, when: dt.datetime, units: int) -> tuple[str, str]:
    enter = d["action"].startswith("ENTER")
    head = f"Trend Rider {when:%d %b %H:%M} IST: {'ENTER likely' if enter else 'NO ENTRY'}"
    lines = [head, f"Nifty {price:,.2f} (live, treated as close); 20 days ago {d['close_20']:,.0f}",
             f"EMA 9/21 up cross: {'YES' if d['ema_up'] else 'no'}; MACD green flip: {'YES' if d['macd_green'] else 'no'}"]
    if enter:
        p = algo.payoff(units, 0)
        lines += [f"Order (limit, buy hedge first): BUY {d['hedge']} PE, then SELL {d['short']} PE",
                  f"Expiry {d['expiry']:%a %d %b}, {p['lots']} lots ({p['units']:,} units). Hold to expiry.",
                  f"Skip if the credit (SELL {d['short']} PE price - BUY {d['hedge']} PE price) is under {algo.MIN_CREDIT:g} points.",
                  "Enter 15:20-15:25 only if still ENTER. Skip if a position is open or it is an event week.",
                  "Paper first; breaks AGENTS.md 1 as written today."]
    else:
        lines += [f"Why: {r}" for r in d["reasons"]] + [f"Watch: {w}" for w in d["watch"]]
    lines.append("Suggestion only. No order was sent.")
    return head, "\n".join(lines)


def _post(url: str, data: bytes, headers: dict) -> int:
    req = urllib.request.Request(url, data=data, headers=headers, method="POST")
    with urllib.request.urlopen(req, timeout=30) as resp:  # noqa: S310 (fixed https hosts)
        return resp.status


def send_email(subject: str, body: str) -> str:
    to, frm = os.environ.get("ALERT_EMAIL_TO"), os.environ.get("ALERT_EMAIL_FROM")
    if not (to and frm):
        return "email: skipped (ALERT_EMAIL_TO / ALERT_EMAIL_FROM not set)"
    if key := os.environ.get("RESEND_API_KEY"):
        data = json.dumps({"from": frm, "to": [to], "subject": subject, "text": body}).encode()
        return f"email (Resend): HTTP {_post('https://api.resend.com/emails', data, {'Authorization': f'Bearer {key}', 'Content-Type': 'application/json'})}"
    if key := os.environ.get("SENDGRID_API_KEY"):
        data = json.dumps({"personalizations": [{"to": [{"email": to}]}], "from": {"email": frm},
                           "subject": subject, "content": [{"type": "text/plain", "value": body}]}).encode()
        return f"email (SendGrid): HTTP {_post('https://api.sendgrid.com/v3/mail/send', data, {'Authorization': f'Bearer {key}', 'Content-Type': 'application/json'})}"
    return "email: skipped (no RESEND_API_KEY or SENDGRID_API_KEY)"


def send_whatsapp(body: str) -> str:
    sid, token = os.environ.get("TWILIO_ACCOUNT_SID"), os.environ.get("TWILIO_AUTH_TOKEN")
    frm, to = os.environ.get("TWILIO_WHATSAPP_FROM"), os.environ.get("ALERT_WHATSAPP_TO")
    if not (sid and token and frm and to):
        return "whatsapp: skipped (Twilio settings not set)"
    auth = base64.b64encode(f"{sid}:{token}".encode()).decode()
    data = urllib.parse.urlencode({"From": frm, "To": to, "Body": body[:1500]}).encode()
    url = f"https://api.twilio.com/2010-04-01/Accounts/{sid}/Messages.json"
    return f"whatsapp (Twilio): HTTP {_post(url, data, {'Authorization': f'Basic {auth}', 'Content-Type': 'application/x-www-form-urlencoded'})}"


def run(now: dt.datetime, dry_run: bool, force: bool) -> None:
    if now.weekday() >= 5 and not force:
        print(f"{now:%a %H:%M} IST: weekend, nothing to do")
        return
    if not force and not (START <= now.time() <= dt.time(15, 31)):
        print(f"{now:%H:%M} IST: outside 15:00-15:30, nothing to do")
        return
    bars, price, when = fetch()
    if when.date() != now.date() and not force:
        print(f"{now:%H:%M} IST: last price is from {when:%d %b} (holiday?), nothing to do")
        return
    stale = now - when > MAX_AGE and not force
    units = int(os.environ.get("ALERT_UNITS", algo.DEFAULT_UNITS))
    if stale:
        subject = f"Trend Rider {now:%d %b %H:%M}: price data stale"
        body = (f"Nifty price is from {when:%H:%M} IST, more than 5 minutes old. No signal given "
                "(fail closed). Check the chart yourself.\nNo order was sent.")
        enter = False
    else:
        d = algo.decide(when.date(), now=when.date(), bars=bars, busy_until=None)
        enter = d["action"].startswith("ENTER")
        subject, body = message(d, price, when, units)
    if not (due(now, enter) or force or stale):
        print(f"{now:%H:%M} IST: {subject.split(': ', 1)[1]}, no message due")
        return
    print(body)
    if dry_run:
        print("\n(dry run: nothing sent)")
        return
    for result in (_safe(send_email, subject, body), _safe(send_whatsapp, body)):
        print(result)


def _safe(fn, *args) -> str:
    try:
        return fn(*args)
    except Exception as exc:  # noqa: BLE001 (one channel failing must not stop the other)
        return f"{fn.__name__}: FAILED ({type(exc).__name__}: {getattr(exc, 'code', '')})"


def main() -> None:
    p = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    p.add_argument("--dry-run", action="store_true", help="print the message, send nothing")
    p.add_argument("--force", action="store_true", help="ignore the time window and holidays")
    a = p.parse_args()
    run(dt.datetime.now(IST), a.dry_run, a.force)


if __name__ == "__main__":
    main()
