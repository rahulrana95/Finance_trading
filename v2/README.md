# v2: stock screener and dip-buying assistant

**Status: design drafted, waiting for owner approval. No application code yet.**

A small personal app: a table of stable, recovering stocks, buy-zone recommendations
(shares, futures or both), paper trading against real prices, and open trades with profit
or loss. One Python service on Railway serving a React single-page app; Railway Postgres for the
database and sign-in.

| Document | Contents |
|---|---|
| `docs/PRD.md` | What it does, user stories with acceptance criteria, owner decisions needed |
| `docs/ARCHITECTURE.md` | Components, repository layout, data flow, modes, security |
| `docs/DESIGN.md` | Definitions, data model, formulas, services, API, build order |
| `docs/TEST_PLAN.md` | The 148 test cases to be written first |

The research behind the rules is in `../research/2026-11-market-moves/`.
`../AGENTS.md` remains the highest authority; see PRD section 8 for the decisions that
only the owner can make.

## Code rules for v2 (owner, 2026-11-17)

These add to `../ENGINEERING.md` and `../TESTING.md`:

- **Small modules.** One job per file; split before a file gets long.
- **Standard packages first.** Settings, middleware, static files, validation and similar
  come from well-known libraries (pydantic-settings, Starlette middleware and StaticFiles,
  asgi-correlation-id). Write our own only when nothing suitable exists.
- **Constants in one place.** `backend/src/steady/constants.py`; the interface keeps its own
  in one file too. No repeated literals.
- **No repetition.** Shared helpers and middleware instead of copy-paste.
- **100% unit tests** (`tests/unit`) and **100% route-level tests** (`tests/integration`,
  through the real app). Coverage is enforced at 100% line and branch.

## Live signals (T4.28)

`backend/src/steady/signals/`: buy and exit recommendations on three horizons, tracked as
paper trades so their accuracy can be measured. It sends no orders.

| Part | File |
|---|---|
| Rules per horizon (short 1–7 trading days, medium up to 3 months, long 3–8 months) | `signals/rules.py` |
| Pre-trade check: Nifty 500 only, long only, 5% per stock, 2 per industry, Rs 20 L paper capital, kill switch, prices under 5 minutes old | `signals/guard.py` |
| Every 5 minutes 09:15–15:30: exits first (stop, target, time limit, exit signal; never on the buy day), then new buys | `signals/engine.py`, `scheduler.py` |
| Paper trades rebuilt from append-only events; win rate, average return and R per horizon | `signals/book.py` |
| Delivery charges (STT, exchange, SEBI, stamp, GST, depository) | `signals/costs.py` |
| Live prices from Dhan (batches of 1,000, one request a second) | `adapters/dhan_quotes.py` |
| API: `GET /api/signals` | `api/signals.py` |

Settings (environment only, never committed): `STEADY_DHAN_CLIENT_ID`,
`STEADY_DHAN_ACCESS_TOKEN`; without both, every check logs "No live price feed" and nothing
trades. `STEADY_SCHEDULER=true` runs the checks; `STEADY_DATABASE_URL` keeps the events.

The rules are starting points to be measured, not proven edges. AGENTS.md section 10 keeps
this to the Nifty 500, delivery (no same-day exits) and long only; widening it to all NSE
stocks, intraday or short selling needs an owner change to that section.
