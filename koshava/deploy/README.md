# Koshava on a DigitalOcean droplet

One droplet runs two containers: Koshava (app + API) and Caddy (HTTPS, renewed by itself).
Koshava only suggests trades; it sends no orders and holds no broker keys.

## Needs

- Ubuntu or Debian droplet, 1 GB memory or more (the script adds swap for the build).
- Ports 80 and 443 open and not used by anything else on the droplet
  (`sudo ss -ltnp | grep -E ':80 |:443 '` should print nothing).
- An address: your own domain pointed at the droplet, or the free
  `<droplet-ip-with-dashes>.sslip.io` (for IP 203.0.113.10: `203-0-113-10.sslip.io`).

## Steps

1. SSH to the droplet and run:

   ```bash
   curl -fsSL https://raw.githubusercontent.com/rahulrana95/Finance_trading/claude/wizardly-shannon-w509vv/koshava/deploy/deploy.sh | sudo bash
   ```

   The first run installs Docker, clones the repo to `/opt/koshava/Finance_trading`, creates
   `koshava/deploy/.env` with a random session secret, and stops to ask for the rest.

2. Google Cloud Console → APIs & Services → Credentials → Create OAuth client ID →
   Web application. Authorized JavaScript origin: `https://<your SITE_ADDRESS>`. No redirect
   URI is needed. Copy the client ID.

3. Edit `/opt/koshava/Finance_trading/koshava/deploy/.env`: set `SITE_ADDRESS`,
   `KOSHAVA_GOOGLE_CLIENT_ID` and `KOSHAVA_ALLOWED_EMAILS`. Keep it on the droplet only.

4. Run the same command again. It builds (a few minutes the first time) and starts.
   Open `https://<SITE_ADDRESS>`.

## Later

- Update to the latest code: run the same command.
- Logs: `cd /opt/koshava/Finance_trading/koshava/deploy && sudo docker compose logs -f koshava`
- Stop: `sudo docker compose down` in that folder.
- Sign everyone out: change `KOSHAVA_SESSION_SECRET` in `.env`, then run the command again.
