# Multi-stage production Dockerfile for Allowance v5.0
# Stage 1: Build React 18 + Tailwind Frontend
FROM node:18-alpine AS frontend-builder
WORKDIR /app/frontend

COPY frontend/package*.json ./
RUN npm ci

COPY frontend/ ./
RUN npm run build

# Stage 2: Production Python ASGI Runtime
FROM python:3.11-slim
WORKDIR /app

ENV PYTHONUNBUFFERED=1 \
    PYTHONPATH=. \
    APP_ENV=production \
    PORT=8000 \
    DB_PATH=/data/allowance.db \
    ALLOW_DEMO_RESET=false

COPY requirements.txt ./
RUN pip install --no-cache-dir -r requirements.txt

# Copy backend application and server scripts
COPY backend/ backend/
COPY scripts/ scripts/

# Copy pre-built frontend distribution from stage 1
COPY --from=frontend-builder /app/frontend/dist /app/frontend/dist

# Run as non-root user with persistent /data directory for SQLite WAL
RUN useradd --create-home --shell /bin/bash appuser \
    && mkdir -p /data \
    && chown -R appuser:appuser /app /data

USER appuser

EXPOSE 8000

HEALTHCHECK --interval=30s --timeout=5s --start-period=10s --retries=3 \
    CMD python -c "import urllib.request; urllib.request.urlopen('http://127.0.0.1:8000/health', timeout=3)" || exit 1

# Single ASGI worker required for SQLite WAL single-writer + in-process worker pool
CMD ["uvicorn", "backend.app.api:app", "--host", "0.0.0.0", "--port", "8000", "--workers", "1"]
