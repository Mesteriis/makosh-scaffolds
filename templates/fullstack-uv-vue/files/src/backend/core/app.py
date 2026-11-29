"""The application's bootstrap: the FastAPI app with the root router."""

{{#probed}}
from collections.abc import AsyncIterator
from contextlib import asynccontextmanager

{{/probed}}
from fastapi import FastAPI

from api.router import router
{{#db}}
from core.db.session import dispose
{{/db}}
{{#jobs}}
from core.jobs.broker import close
{{/jobs}}
{{#probed}}


@asynccontextmanager
async def lifespan(_: FastAPI) -> AsyncIterator[None]:
{{#db}}
{{^jobs}}
    """The engine is made on the first request that needs it and closed when the server stops."""
{{/jobs}}
{{#jobs}}
    """The engine and the jobs' broker are made on the first request that needs them and closed when the server
    stops."""
{{/jobs}}
{{/db}}
{{^db}}
    """The jobs' broker is made on the first request that needs it and closed when the server stops."""
{{/db}}
    yield
{{#db}}
    await dispose()
{{/db}}
{{#jobs}}
    await close()
{{/jobs}}
{{/probed}}


def create_app() -> FastAPI:
{{#probed}}
    app = FastAPI(title="{{name}}", version="0.1.0", lifespan=lifespan)
{{/probed}}
{{^probed}}
    app = FastAPI(title="{{name}}", version="0.1.0")
{{/probed}}
    app.include_router(router)
    return app
