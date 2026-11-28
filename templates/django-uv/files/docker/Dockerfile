# syntax=docker/dockerfile:1
# Built from the repository root (docker compose -f docker/compose.yaml); the image holds the site's folder only.
# Pin the base images by digest before a release: docker buildx imagetools inspect <image>.
{{#tool=uv}}
FROM ghcr.io/astral-sh/uv:0.13.10 AS uv

FROM python:{{python}}-slim AS build
COPY --from=uv /uv /usr/local/bin/uv
ENV UV_COMPILE_BYTECODE=1 UV_LINK_MODE=copy UV_PYTHON_DOWNLOADS=0
WORKDIR /app
RUN --mount=type=cache,target=/root/.cache/uv \
    --mount=type=bind,source=src/web/uv.lock,target=uv.lock \
    --mount=type=bind,source=src/web/pyproject.toml,target=pyproject.toml \
    uv sync --locked --no-dev
{{/tool}}
{{#tool=poetry}}
FROM python:{{python}}-slim AS build
RUN pip install --no-cache-dir poetry==2.5.2
ENV POETRY_VIRTUALENVS_IN_PROJECT=1 POETRY_NO_INTERACTION=1
WORKDIR /app
COPY src/web/pyproject.toml src/web/poetry.lock ./
RUN poetry install --only main
{{/tool}}

FROM python:{{python}}-slim
RUN groupadd --system --gid 10001 app && useradd --system --uid 10001 --gid app --no-create-home app
COPY --from=build --chown=10001:10001 /app/.venv /app/.venv
WORKDIR /app
COPY --chown=10001:10001 src/web /app
ENV PATH="/app/.venv/bin:$PATH" PYTHONUNBUFFERED=1
USER 10001:10001
EXPOSE 8000
# Docker runs the process, so gunicorn's control socket (for gunicornc, in the home the app user has not) is off.
CMD ["gunicorn", "--bind", "0.0.0.0:8000", "--no-control-socket", "config.wsgi"]
