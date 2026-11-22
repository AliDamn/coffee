# syntax=docker/dockerfile:1
# DALA Coffee: FastAPI backend + static pixel frontend in one image.
#
#   docker compose up --build          # run (see docker-compose.yml)
#   docker build --target test .       # run pytest + bandit inside the build

ARG PYTHON_VERSION=3.13

FROM python:${PYTHON_VERSION}-slim AS base
ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    PIP_NO_CACHE_DIR=1 \
    PIP_DISABLE_PIP_VERSION_CHECK=1
WORKDIR /app

# ---- dependencies (cached until requirements.txt changes) ----
FROM base AS deps
COPY backend/requirements.txt .
RUN pip install --prefix=/install -r requirements.txt

# ---- optional: tests + SAST, fails the build on any error ----
FROM base AS test
COPY --from=deps /install /usr/local
COPY backend/requirements.txt backend/requirements-dev.txt ./
RUN pip install -r requirements-dev.txt
COPY backend/ ./
COPY dala-coffee/ ./frontend/
ENV DALA_FRONTEND_DIR=/app/frontend
RUN python -m pytest -p no:warnings && bandit -q -c pyproject.toml -r app scripts

# ---- runtime ----
FROM base AS runtime
RUN groupadd --system --gid 10001 dala \
 && useradd --system --uid 10001 --gid dala --no-create-home --shell /usr/sbin/nologin dala \
 && mkdir /data && chown dala:dala /data
COPY --from=deps /install /usr/local
COPY backend/app ./app
COPY backend/scripts ./scripts
COPY backend/sql ./sql
COPY dala-coffee/ ./frontend/
COPY --chmod=0755 docker-entrypoint.sh /usr/local/bin/docker-entrypoint.sh

ENV DALA_DATABASE_URL=sqlite:////data/dala.db \
    DALA_FRONTEND_DIR=/app/frontend \
    PORT=8000

USER dala
VOLUME ["/data"]
EXPOSE 8000

HEALTHCHECK --interval=30s --timeout=3s --start-period=10s --retries=3 \
  CMD python -c "import urllib.request,sys; sys.exit(0 if urllib.request.urlopen('http://127.0.0.1:8000/api/health', timeout=2).status == 200 else 1)"

ENTRYPOINT ["docker-entrypoint.sh"]
