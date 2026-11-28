"""The application's bootstrap: the FastAPI app with the root router."""

from fastapi import FastAPI

from api.router import router


def create_app() -> FastAPI:
    app = FastAPI(title="{{name}}", version="0.1.0")
    app.include_router(router)
    return app
