#!/usr/bin/env bash
# Installs or updates Koshava on an Ubuntu/Debian droplet. Run as root (or with sudo):
#   curl -fsSL https://raw.githubusercontent.com/rahulrana95/Finance_trading/claude/wizardly-shannon-w509vv/koshava/deploy/deploy.sh | sudo bash
# Safe to run again: it pulls the latest code and rebuilds.
set -euo pipefail

BRANCH="${BRANCH:-claude/wizardly-shannon-w509vv}"
REPO="${REPO:-https://github.com/rahulrana95/Finance_trading.git}"
DIR="${DIR:-/opt/koshava/Finance_trading}"

say() { printf '\n== %s\n' "$*"; }

if ! command -v docker >/dev/null 2>&1; then
  say "Installing Docker"
  curl -fsSL https://get.docker.com | sh
fi
command -v git >/dev/null 2>&1 || { apt-get update -qq && apt-get install -y -qq git; }

# The web build needs about 1.5 GB of memory; small droplets get a 2 GB swap file once.
mem_mb=$(free -m | awk '/^Mem:/{print $2}')
if [ "$mem_mb" -lt 2000 ] && ! swapon --show | grep -q '/swapfile'; then
  say "Adding 2 GB swap (droplet has ${mem_mb} MB memory)"
  fallocate -l 2G /swapfile && chmod 600 /swapfile && mkswap /swapfile >/dev/null && swapon /swapfile
  grep -q '^/swapfile ' /etc/fstab || echo '/swapfile none swap sw 0 0' >> /etc/fstab
fi

say "Getting code ($BRANCH)"
if [ -d "$DIR/.git" ]; then
  git -C "$DIR" fetch -q origin "$BRANCH"
  git -C "$DIR" checkout -q -B "$BRANCH" "origin/$BRANCH"
else
  mkdir -p "$(dirname "$DIR")"
  git clone -q -b "$BRANCH" "$REPO" "$DIR"
fi

cd "$DIR/koshava/deploy"
if [ ! -f .env ]; then
  cp env.example .env
  chmod 600 .env
fi
if grep -q '^KOSHAVA_SESSION_SECRET=$' .env; then
  sed -i "s|^KOSHAVA_SESSION_SECRET=$|KOSHAVA_SESSION_SECRET=$(openssl rand -hex 32)|" .env
fi
missing=$(grep -E '^(SITE_ADDRESS|KOSHAVA_GOOGLE_CLIENT_ID|KOSHAVA_ALLOWED_EMAILS)=$' .env | cut -d= -f1 || true)
if [ -n "$missing" ]; then
  say "Fill in these lines in $DIR/koshava/deploy/.env, then run this script again:"
  echo "$missing"
  exit 1
fi

say "Building and starting (first build takes a few minutes)"
docker compose up -d --build
docker image prune -f >/dev/null

site=$(grep '^SITE_ADDRESS=' .env | cut -d= -f2)
say "Done. Open https://$site"
docker compose ps
