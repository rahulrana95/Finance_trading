# Koshava

Shows what each Nifty algo in `strategies/` says today, with its backtest. Suggestions only:
it sends no orders and holds no broker keys (AGENTS.md).

One project, one server (a modular monolith):

| Folder | What |
|---|---|
| `api/` | Python (FastAPI): Google sign-in, sessions, algo decisions and results, serves the built web app |
| `web/` | Angular + PrimeNG app |
| `contract/enums.json` | The single source of truth for names and numbers both sides use |
| `e2e/` | End-to-end tests on the real server (only Google and the strategy code are faked) |
