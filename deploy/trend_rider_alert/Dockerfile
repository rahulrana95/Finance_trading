# Trend Rider pre-close alert (DigitalOcean App Platform scheduled job).
# Build context: repository root. Standard library only, so no pip install.
FROM python:3.12-slim
WORKDIR /app
ENV PYTHONUNBUFFERED=1 PYTHONDONTWRITEBYTECODE=1
COPY strategies/nifty50_9_21_ema_cross_spread_cross_pilot/signal.py strategies/nifty50_9_21_ema_cross_spread_cross_pilot/
COPY strategies/nifty50_9_21_ema_cross_spread_cross_pilot/research/*.py strategies/nifty50_9_21_ema_cross_spread_cross_pilot/research/
COPY strategies/nifty50_macd_flip_spread_green_flip/signal.py strategies/nifty50_macd_flip_spread_green_flip/
COPY strategies/nifty50_macd_flip_spread_green_flip/research/*.py strategies/nifty50_macd_flip_spread_green_flip/research/
COPY strategies/nifty50_trend_put_spread_trend_rider/signal.py strategies/nifty50_trend_put_spread_trend_rider/alert.py strategies/nifty50_trend_put_spread_trend_rider/
USER nobody
CMD ["python3", "strategies/nifty50_trend_put_spread_trend_rider/alert.py"]
