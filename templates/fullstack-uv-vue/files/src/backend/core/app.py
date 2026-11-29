"""The application's bootstrap: the FastAPI app with the root router."""

{{#db}}
from collections.abc import AsyncIterator
from contextlib import asynccontextmanager

{{/db}}
from fastapi import FastAPI

from api.router import router
{{#db}}
from core.db.session import dispose


@asynccontextmanager
async def lifespan(_: FastAPI) -> AsyncIterator[None]:
    """The engine is made on the first request that needs it and closed when the server stops."""
    yield
    await dispose()
{{/db}}


def create_app() -> FastAPI:
{{#db}}
    app = FastAPI(title="{{name}}", version="0.1.0", lifespan=lifespan)
{{/db}}
{{^db}}
    app = FastAPI(title="{{name}}", version="0.1.0")
{{/db}}
    app.include_router(router)
    return app
