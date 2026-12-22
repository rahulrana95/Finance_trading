# Koshava: one image, one server. Build the Angular app, then run FastAPI, which serves
# /api/* and the built app at the same address. Built from the repository root because the
# algos' signal code lives in strategies/.
FROM node:22-slim AS web
WORKDIR /koshava/web
COPY koshava/web/package.json koshava/web/package-lock.json koshava/web/.npmrc ./
RUN npm ci
COPY koshava/contract /koshava/contract
COPY koshava/web/ ./
RUN npx ng build

FROM python:3.13-slim
RUN pip install --no-cache-dir uv
WORKDIR /repo/koshava/api
COPY koshava/api/pyproject.toml koshava/api/uv.lock koshava/api/README.md ./
COPY koshava/api/src ./src
RUN uv sync --frozen --no-dev
COPY koshava/contract /repo/koshava/contract
COPY strategies /repo/strategies
COPY --from=web /koshava/web/dist/web/browser /app/static
ENV KOSHAVA_STATIC_DIR=/app/static
# Railway terminates TLS in front of the app, so cookies stay Secure (the default).
CMD ["sh", "-c", "exec uv run --no-dev uvicorn koshava.main:app --host 0.0.0.0 --port ${PORT:-8000} --proxy-headers --forwarded-allow-ips='*'"]
