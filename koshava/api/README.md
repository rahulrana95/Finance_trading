# Koshava API

The Python half of Koshava (`koshava/`): Google sign-in with a 30-day sliding session, today's
decision for each Nifty algo in `strategies/`, and their backtest results. In production it
also serves the built Angular app (`koshava/web`) from the same address.

It only suggests. It sends no orders and holds no broker keys.

    uv sync
    uv run pytest --cov --cov-branch          # 100% line + branch
    uv run ruff check . && uv run mypy

Settings (environment, prefix `KOSHAVA_`): see `src/koshava/config.py`.
