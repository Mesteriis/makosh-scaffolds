{{^contract}}
"""The application's bootstrap: the FastAPI app with the root router."""
{{/contract}}
{{#contract}}
"""The application's bootstrap: the FastAPI app with the root router, its error answers and its OpenAPI document
(core/errors/http.py, docs/adr/0009)."""
{{/contract}}

{{#lifespan}}
from collections.abc import AsyncIterator
from contextlib import asynccontextmanager

{{/lifespan}}
from fastapi import FastAPI

from api.router import router
{{#db}}
from core.db.session import dispose
{{/db}}
{{#contract}}
from core.errors.http import install, operation_id
{{/contract}}
{{#jobs}}
from core.jobs.broker import close
{{/jobs}}
{{#telemetry}}
from core.observability.metrics import expose_metrics
from core.observability.requests import RequestIdMiddleware
from core.observability.setup import setup_observability, shutdown_observability
from core.observability.tracing import instrument_app
{{/telemetry}}
{{#lifespan}}


@asynccontextmanager
async def lifespan(_: FastAPI) -> AsyncIterator[None]:
{{^telemetry}}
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
{{/telemetry}}
{{#telemetry}}
    """What the requests opened is closed when the server stops, the telemetry last: what is left of it is sent
    within its budget (core/observability/setup.py)."""
{{/telemetry}}
    yield
{{#db}}
    await dispose()
{{/db}}
{{#jobs}}
    await close()
{{/jobs}}
{{#telemetry}}
    shutdown_observability()
{{/telemetry}}
{{/lifespan}}


def create_app() -> FastAPI:
{{#telemetry}}
    setup_observability("api")
{{/telemetry}}
{{^contract}}
{{#lifespan}}
    app = FastAPI(title="{{name}}", version="0.1.0", lifespan=lifespan)
{{/lifespan}}
{{^lifespan}}
    app = FastAPI(title="{{name}}", version="0.1.0")
{{/lifespan}}
{{/contract}}
{{#contract}}
    app = FastAPI(
        title="{{name}}",
        version="0.1.0",
{{#lifespan}}
        lifespan=lifespan,
{{/lifespan}}
        generate_unique_id_function=operation_id,
    )
{{/contract}}
    app.include_router(router)
{{#contract}}
    install(app)
{{/contract}}
{{#telemetry}}
    app.add_middleware(RequestIdMiddleware)
    expose_metrics(app)
    instrument_app(app)
{{/telemetry}}
    return app
