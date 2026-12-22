# Koshava

Shows what each Nifty algo in `strategies/` says today, with its backtest. Suggestions only:
it sends no orders and holds no broker keys (AGENTS.md).

One project, one server (a modular monolith):

| Folder | What |
|---|---|
| `api/` | Python (FastAPI): Google sign-in, sessions, algo decisions and results, serves the built web app |
| `web/` | Angular + PrimeNG app |
| `contract/enums.json` | The single source of truth for names and numbers both sides use |
| `e2e/server.py` | The real server for end-to-end tests, faking only Google and the strategy code; the Playwright tests are in `web/e2e/` |
| `Dockerfile` | One image: builds the web app, serves it and the API from one process |
| `deploy/` | Droplet deploy: Compose with Caddy (HTTPS) and a one-command `deploy.sh` |

## Settings (environment variables, set in `deploy/.env` on the server, never committed)

| Name | What |
|---|---|
| `KOSHAVA_GOOGLE_CLIENT_ID` | OAuth client ID (Web application) from Google Cloud |
| `KOSHAVA_ALLOWED_EMAILS` | Comma-separated Google accounts that may sign in |
| `KOSHAVA_SESSION_SECRET` | 32+ random characters; signs the session cookie |

Without these, sign-in is off and the algo API answers 503 (fails closed).
