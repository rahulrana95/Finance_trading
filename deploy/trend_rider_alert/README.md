# Trend Rider pre-close alert on DigitalOcean

Runs `strategies/nifty50_trend_put_spread_trend_rider/alert.py` every 5 minutes from
15:00 to 15:30 IST on weekdays, and sends email (Resend or SendGrid) and WhatsApp (Twilio).
It only suggests trades. It sends no orders.

When it messages: 15:00 (status), 15:05–15:25 only while the live price gives ENTER, and
15:30 (status at the close). Holidays and weekends: nothing. Stale price (more than 5
minutes old): a "data stale" message and no signal.

## Before you start (once)

1. **Resend** (resend.com): sign up, verify a sending domain or use their test sender, and
   create an API key. Or **SendGrid**: create an API key and a verified sender.
2. **Twilio** (twilio.com): sign up and open Messaging → Try WhatsApp. From your phone,
   send the "join ..." code to the sandbox number. Note your Account SID, Auth Token and
   the sandbox number (for example `whatsapp:+14155238886`).

## Create the job in DigitalOcean (dashboard, about 10 minutes)

1. **Apps → Create App → GitHub.** Allow DigitalOcean's GitHub app to read
   `rahulrana95/Finance_trading`. Branch: `claude/wizardly-shannon-w509vv` (or `main` after
   merge). Source directory: `/`.
2. DigitalOcean detects a service. Edit it:
   - **Resource type: Job**, **When: Scheduled**.
   - **Cron: `0-30/5 15 * * 1-5`**, **time zone: Asia/Kolkata (IST)**.
   - **Build: Dockerfile**, path `deploy/trend_rider_alert/Dockerfile`.
   - **Size:** the smallest (it runs for a few seconds).
3. **Environment variables** (tick **Encrypt** for every key and token):

   | Name | Value |
   |---|---|
   | `ALERT_EMAIL_TO` | your email |
   | `ALERT_EMAIL_FROM` | the sender you verified in Resend / SendGrid |
   | `RESEND_API_KEY` *or* `SENDGRID_API_KEY` | the key (encrypted) |
   | `TWILIO_ACCOUNT_SID` | from Twilio (encrypted) |
   | `TWILIO_AUTH_TOKEN` | from Twilio (encrypted) |
   | `TWILIO_WHATSAPP_FROM` | `whatsapp:+14155238886` (the sandbox number) |
   | `ALERT_WHATSAPP_TO` | `whatsapp:+91` and your number |
   | `ALERT_UNITS` | `7500` (or your size) |

4. **Region:** Bangalore (BLR1). Create.

## Test it

In the app's console (or locally with the same variables set):

```bash
python3 strategies/nifty50_trend_put_spread_trend_rider/alert.py --force
```

`--force` ignores the 15:00–15:30 window and sends today's status now. `--dry-run` prints the
message without sending. The output shows `HTTP 200`/`201`/`202` per channel when sending
worked; a failed channel prints its HTTP error code but never a key.

## Rules it keeps

- No orders, ever. It does not write the signal log, so a 15:05 "maybe" never counts as a trade.
- It cannot see your positions: "one position at a time" and event weeks are yours to check.
- Keys only in DigitalOcean's encrypted variables, never in git or chat (AGENTS.md §7).
