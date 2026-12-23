"""Live buy / exit signals on three horizons, tracked as paper trades (AGENTS.md section 10).

Every 5 minutes in market hours: live prices for the Nifty 500, rules per horizon, a code
check of the paper limits before any trade opens, and stops, targets, time limits and exit
signals for open trades. Everything is an append-only event, so accuracy is measurable.
It sends no orders.
"""
