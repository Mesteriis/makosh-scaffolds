# syntax=docker/dockerfile:1
# Built from the repository root (docker compose -f docker/compose.yaml); the image holds src/backend/ only.
# Pin the base images by digest before a release: docker buildx imagetools inspect <image>.
FROM ghcr.io/astral-sh/uv:0.13.10 AS uv

FROM python:{{python}}-slim AS build
COPY --from=uv /uv /usr/local/bin/uv
ENV UV_COMPILE_BYTECODE=1 UV_LINK_MODE=copy UV_PYTHON_DOWNLOADS=0
WORKDIR /app
RUN --mount=type=cache,target=/root/.cache/uv \
    --mount=type=bind,source=src/backend/uv.lock,target=uv.lock \
    --mount=type=bind,source=src/backend/pyproject.toml,target=pyproject.toml \
    uv sync --locked --no-dev
COPY src/backend /app

FROM python:{{python}}-slim
RUN groupadd --system --gid 10001 app && useradd --system --uid 10001 --gid app --no-create-home app
COPY --from=build --chown=10001:10001 /app /app
ENV PATH="/app/.venv/bin:$PATH" API_HOST=0.0.0.0
USER 10001:10001
WORKDIR /app
EXPOSE 8000
CMD ["python", "main.py"]
