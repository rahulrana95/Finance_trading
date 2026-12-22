# Koshava on a DigitalOcean droplet

One droplet runs two containers: Koshava (app + API) and Caddy (HTTPS, renewed by itself).
Koshava only suggests trades; it sends no orders and holds no broker keys.

## Needs

- Ubuntu or Debian droplet, 1 GB memory or more (the script adds swap for the build).
- Ports 80 and 443 open and not used by anything else on the droplet
  (`sudo ss -ltnp | grep -E ':80 |:443 '` should print nothing).
- An address: your own domain pointed at the droplet, or the free
  `<droplet-ip-with-dashes>.sslip.io` (for IP 203.0.113.10: `203-0-113-10.sslip.io`).

## One command (from your laptop)

Deploys the latest `master`: clones the repo into `~/Finance_trading` on the droplet if it is
missing, pulls, installs Docker once, builds, starts, and waits until the site answers.

```bash
ssh root@<droplet-ip> 'curl -fsSL https://raw.githubusercontent.com/rahulrana95/Finance_trading/master/koshava/deploy/deploy.sh | bash'
```

Until Koshava is merged into `master`, deploy the working branch instead:

```bash
ssh root@<droplet-ip> 'curl -fsSL https://raw.githubusercontent.com/rahulrana95/Finance_trading/claude/wizardly-shannon-w509vv/koshava/deploy/deploy.sh | BRANCH=claude/wizardly-shannon-w509vv bash'
```

## First time only

1. Run the command. It stops and lists the settings to fill in
   (`~/Finance_trading/koshava/deploy/.env`; a random session secret is already there).
2. Google Cloud Console → APIs & Services → Credentials → Create OAuth client ID →
   Web application. Authorized JavaScript origin: `https://<SITE_ADDRESS>`. Copy the client ID.
3. On the droplet: `nano ~/Finance_trading/koshava/deploy/.env` and set `SITE_ADDRESS`
   (e.g. `162-243-100-81.sslip.io` style for an IP), `KOSHAVA_GOOGLE_CLIENT_ID` and
   `KOSHAVA_ALLOWED_EMAILS`.
4. Run the command again.

## Later

- Update to the latest code: run the same one command.
- Logs: `cd ~/Finance_trading/koshava/deploy && sudo docker compose logs -f koshava`
- Stop: `sudo docker compose down` in that folder.
- Sign everyone out: change `KOSHAVA_SESSION_SECRET` in `.env`, then run the command again.
