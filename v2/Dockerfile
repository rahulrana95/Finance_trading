# One image: build the interface, then run the Python service that serves it and the API.
# Built from the repository root so the v1 engine package (backend/, fintrade) is included.
FROM node:22-slim AS ui
WORKDIR /ui
RUN npm install -g pnpm@10
COPY v2/ui/package.json v2/ui/pnpm-lock.yaml ./
RUN pnpm install --frozen-lockfile
COPY v2/ui/ ./
# The hosted build reads the stock table from the server; everything else is still sample data.
ENV VITE_API_MODE=live
RUN pnpm build

FROM python:3.13-slim
RUN pip install --no-cache-dir uv
COPY backend/pyproject.toml backend/README.md /repo/backend/
COPY backend/src /repo/backend/src
WORKDIR /repo/v2/backend
COPY v2/backend/pyproject.toml v2/backend/uv.lock v2/backend/README.md ./
COPY v2/backend/src ./src
RUN uv sync --frozen --no-dev
COPY --from=ui /ui/dist /app/static
ENV STEADY_STATIC_DIR=/app/static
ENV STEADY_SCHEDULER=true
CMD ["sh", "-c", "STEADY_VERSION=${RAILWAY_GIT_COMMIT_SHA:-dev} exec uv run --no-dev uvicorn steady.main:app --host 0.0.0.0 --port ${PORT:-8000}"]
