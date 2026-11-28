"""The HTTP application. Its OpenAPI document is kept in specs/openapi/; `make openapi` writes it again."""

from fastapi import FastAPI


def create_app() -> FastAPI:
    app = FastAPI(title="{{name}}", version="0.1.0")

    @app.get("/health")
    async def health() -> dict[str, str]:
        return {"status": "ok"}

    return app
