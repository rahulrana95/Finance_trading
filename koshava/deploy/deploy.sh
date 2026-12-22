#!/usr/bin/env bash
# Deploys the latest Koshava to this server. Safe to run again: each run pulls and rebuilds.
#
#   cd ~ && clone the repo if missing -> pull the latest branch -> install Docker (once)
#   -> build -> start -> wait until https://<SITE_ADDRESS>/api/health answers.
#
# Single command from your laptop (deploys master):
#   ssh root@<droplet-ip> 'curl -fsSL https://raw.githubusercontent.com/rahulrana95/Finance_trading/master/koshava/deploy/deploy.sh | bash'
# Another branch: put BRANCH=<name> before bash, and use that branch in the URL too.
set -euo pipefail

BRANCH="${BRANCH:-master}"
REPO="${REPO:-https://github.com/rahulrana95/Finance_trading.git}"
DIR="${DIR:-$HOME/Finance_trading}"
HEALTH_TRIES="${HEALTH_TRIES:-60}"

say() { printf '\n== %s\n' "$*"; }
fail() { printf '\n!! %s\n' "$*" >&2; exit 1; }

[ "$(id -u)" -eq 0 ] || fail "Run as root (or with sudo)."

# One deploy at a time.
exec 9>/tmp/koshava-deploy.lock
flock -n 9 || fail "Another deploy is running."

cd "$HOME"

if ! command -v docker >/dev/null 2>&1; then
  say "Installing Docker"
  curl -fsSL https://get.docker.com | sh
fi
if ! command -v git >/dev/null 2>&1 || ! command -v openssl >/dev/null 2>&1; then
  apt-get update -qq && apt-get install -y -qq git openssl
fi

# The web build needs about 1.5 GB of memory; small droplets get a 2 GB swap file once.
mem_mb=$(free -m | awk '/^Mem:/{print $2}')
if [ "$mem_mb" -lt 2000 ] && ! swapon --show | grep -q '/swapfile'; then
  say "Adding 2 GB swap (droplet has ${mem_mb} MB memory)"
  fallocate -l 2G /swapfile && chmod 600 /swapfile && mkswap /swapfile >/dev/null && swapon /swapfile
  grep -q '^/swapfile ' /etc/fstab || echo '/swapfile none swap sw 0 0' >> /etc/fstab
fi

say "Getting the latest $BRANCH into $DIR"
if [ -d "$DIR/.git" ]; then
  git -C "$DIR" fetch -q origin "$BRANCH" || fail "Branch $BRANCH not found on GitHub."
  git -C "$DIR" checkout -q -B "$BRANCH" "origin/$BRANCH"
  git -C "$DIR" reset -q --hard "origin/$BRANCH"
else
  git clone -q -b "$BRANCH" "$REPO" "$DIR" || fail "Could not clone $BRANCH."
fi
[ -f "$DIR/koshava/deploy/compose.yml" ] || fail "Branch $BRANCH has no koshava/ yet. Merge it first, or set BRANCH."
commit=$(git -C "$DIR" log -1 --format='%h %s')
echo "Commit: $commit"

cd "$DIR/koshava/deploy"
# Settings live only on this server. Reuse them from the older /opt location if present.
if [ ! -f .env ] && [ -f /opt/koshava/Finance_trading/koshava/deploy/.env ]; then
  cp /opt/koshava/Finance_trading/koshava/deploy/.env .env
fi
if [ ! -f .env ]; then
  cp env.example .env
fi
chmod 600 .env
if grep -q '^KOSHAVA_SESSION_SECRET=$' .env; then
  sed -i "s|^KOSHAVA_SESSION_SECRET=$|KOSHAVA_SESSION_SECRET=$(openssl rand -hex 32)|" .env
fi
missing=$(grep -E '^(SITE_ADDRESS|KOSHAVA_GOOGLE_CLIENT_ID|KOSHAVA_ALLOWED_EMAILS)=$' .env | cut -d= -f1 || true)
if [ -n "$missing" ]; then
  say "Fill in these lines in $DIR/koshava/deploy/.env, then run the command again:"
  echo "$missing"
  exit 1
fi
site=$(grep '^SITE_ADDRESS=' .env | cut -d= -f2)

say "Building and starting (the first build takes a few minutes)"
docker compose up -d --build --remove-orphans
docker image prune -f >/dev/null

say "Waiting for https://$site/api/health"
for _ in $(seq "$HEALTH_TRIES"); do
  if curl -fsS --max-time 5 --resolve "$site:443:127.0.0.1" "https://$site/api/health" >/dev/null 2>&1; then
    say "Live: https://$site  ($commit)"
    docker compose ps
    exit 0
  fi
  sleep 3
done
docker compose ps
docker compose logs --tail 40
fail "Not healthy after $((HEALTH_TRIES * 3))s. Logs above. Is port 80/443 open in the firewall?"
