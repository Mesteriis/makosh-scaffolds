# syntax=docker/dockerfile:1
# Built from the repository root (docker compose -f docker/compose.yaml); the image holds the application's folder only.
# Pin the base images by digest before a release: docker buildx imagetools inspect <image>.
FROM ghcr.io/astral-sh/uv:0.13.10 AS uv

FROM python:{{python}}-slim AS build
COPY --from=uv /uv /usr/local/bin/uv
ENV UV_COMPILE_BYTECODE=1 UV_LINK_MODE=copy UV_PYTHON_DOWNLOADS=0
WORKDIR /app
{{#variant=plain}}
RUN --mount=type=cache,target=/root/.cache/uv \
    --mount=type=bind,source=src/service/uv.lock,target=uv.lock \
    --mount=type=bind,source=src/service/pyproject.toml,target=pyproject.toml \
    uv sync --locked --no-dev
COPY src/service /app
{{/variant}}
{{#variant=fastapi}}
RUN --mount=type=cache,target=/root/.cache/uv \
    --mount=type=bind,source=src/api/uv.lock,target=uv.lock \
    --mount=type=bind,source=src/api/pyproject.toml,target=pyproject.toml \
    uv sync --locked --no-dev
COPY src/api /app
{{/variant}}
{{#variant=aiogram}}
RUN --mount=type=cache,target=/root/.cache/uv \
    --mount=type=bind,source=src/bot/uv.lock,target=uv.lock \
    --mount=type=bind,source=src/bot/pyproject.toml,target=pyproject.toml \
    uv sync --locked --no-dev
COPY src/bot /app
{{/variant}}

FROM python:{{python}}-slim
RUN groupadd --system --gid 10001 app && useradd --system --uid 10001 --gid app --no-create-home app
COPY --from=build --chown=10001:10001 /app /app
ENV PATH="/app/.venv/bin:$PATH"
USER 10001:10001
WORKDIR /app
CMD ["python", "main.py"]
