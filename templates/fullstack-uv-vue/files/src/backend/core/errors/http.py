"""How the API answers an error (docs/adr/0009): ApiError, one JSON body for every error of its routes; the responses
a route declares for its errors; the handlers; the OpenAPI document with the codes. An unknown path (404) and a wrong
method (405) stay Starlette's answers, {"detail": "Not Found"} and {"detail": "Method Not Allowed"}: they are not the
API's errors."""

import logging
from typing import Any

from fastapi import FastAPI, Request
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse
from fastapi.routing import APIRoute
from pydantic import BaseModel

from core.errors import INTERNAL_ERROR, VALIDATION_FAILED, AppError, ErrorDefinition, codes
{{#telemetry}}
from core.observability.context import REQUEST_ID_HEADER, bound, request_id
{{/telemetry}}

log = logging.getLogger("api.errors")
REF = "#/components/schemas/{model}"


class ApiErrorDetail(BaseModel):
    field: str | None = None
    message: str


class ApiError(BaseModel):
    code: str
    message: str
    retryable: bool
    request_id: str | None = None
    details: list[ApiErrorDetail] | None = None


def errors(*definitions: ErrorDefinition) -> dict[int | str, dict[str, Any]]:
    """The responses a route declares for the errors it may answer, by status."""
    found: dict[int | str, dict[str, Any]] = {}
    for definition in definitions:
        said = f"{definition.code}: {definition.message}"
        entry = found.setdefault(definition.status, {"model": ApiError, "description": said})
        if entry["description"] != said:
            entry["description"] += "; " + said
    return found


def operation_id(route: APIRoute) -> str:
    """A route's operationId is its function's name: the generated client's function names (docs/adr/0009)."""
    return route.name


def answer(
    definition: ErrorDefinition,
    params: dict[str, object] | None = None,
    details: list[ApiErrorDetail] | None = None,
    request: str | None = None,
    headers: dict[str, str] | None = None,
) -> JSONResponse:
    body = ApiError(
        code=definition.code,
        message=definition.text(params or {}),
        retryable=definition.retryable,
        request_id=request,
        details=details,
    )
    return JSONResponse(body.model_dump(exclude_none=True), status_code=definition.status, headers=headers)


async def app_error(_: Request, error: Exception) -> JSONResponse:
    assert isinstance(error, AppError)
    if str(error):
        log.warning("%s: %s", error.definition.code, error)
{{^telemetry}}
    return answer(error.definition, error.params)
{{/telemetry}}
{{#telemetry}}
    return answer(error.definition, error.params, request=request_id())
{{/telemetry}}


def field(where: tuple[int | str, ...]) -> str | None:
    parts = [str(part) for part in (where[1:] if where[:1] == ("body",) else where)]
    return ".".join(parts) or None


async def invalid(_: Request, error: Exception) -> JSONResponse:
    """422: each field and why, never the value sent (it may be a secret). A field of the body is named as it is, one
    of the query, the path or a header with its place first (query.limit)."""
    assert isinstance(error, RequestValidationError)
    details = [ApiErrorDetail(field=field(problem["loc"]), message=problem["msg"]) for problem in error.errors()]
{{^telemetry}}
    return answer(VALIDATION_FAILED, details=details)
{{/telemetry}}
{{#telemetry}}
    return answer(VALIDATION_FAILED, details=details, request=request_id())
{{/telemetry}}


async def internal(request: Request, error: Exception) -> JSONResponse:
    """500 for an error no route handled: a fixed text, the error in the log. Starlette runs this outside every
    middleware and raises the error again once it has answered, so Sentry, uvicorn and the tests still see it.
{{#telemetry}}
    Outside the middleware the request's context is gone: its id comes from the scope, where RequestIdMiddleware
    keeps it, and the header is set here."""
    found = request.scope.get("state", {}).get("request_id")
    with bound(request=found):
        log.error("unhandled %s", type(error).__name__, exc_info=error)
    return answer(INTERNAL_ERROR, request=found, headers={REQUEST_ID_HEADER: found} if found else None)
{{/telemetry}}
{{^telemetry}}
    """
    log.error("unhandled %s", type(error).__name__, exc_info=error)
    return answer(INTERNAL_ERROR)
{{/telemetry}}


def document(app: FastAPI) -> dict[str, Any]:
    """The OpenAPI document: every error answer is an ApiError, its code one of ErrorCode; one route per operationId."""
    if getattr(app.state, "contract_document", False):
        return app.openapi_schema  # type: ignore[return-value]
    # FastAPI's own document (its title, description, servers, tags…), made once, then changed in place.
    schema = FastAPI.openapi(app)
    seen: set[str] = set()
    for path in schema.get("paths", {}).values():
        for operation in path.values():
            # Two routes of one name would give the client one function for both: stop instead (make check fails).
            if operation["operationId"] in seen:
                raise ValueError(f"the operationId {operation['operationId']} is used by two routes")
            seen.add(operation["operationId"])
            if "422" in operation.get("responses", {}):
                operation["responses"]["422"] = {
                    "description": f"{VALIDATION_FAILED.code}: {VALIDATION_FAILED.message}",
                    "content": {"application/json": {"schema": {"$ref": REF.format(model="ApiError")}}},
                }
    schemas: dict[str, Any] = schema.setdefault("components", {}).setdefault("schemas", {})
    for name in ("HTTPValidationError", "ValidationError"):
        schemas.pop(name, None)
    # ApiError is there even where no route declares one: any route may answer internal_error.
    own = ApiError.model_json_schema(ref_template=REF, mode="serialization")
    schemas.update(own.pop("$defs"))
    own["properties"]["code"] = {"$ref": REF.format(model="ErrorCode")}
    schemas["ApiError"] = own
    schemas["ErrorCode"] = {"type": "string", "enum": codes(), "title": "ErrorCode"}
    schema["components"]["schemas"] = dict(sorted(schemas.items()))
    app.state.contract_document = True
    return schema


def install(app: FastAPI) -> None:
    app.add_exception_handler(AppError, app_error)
    app.add_exception_handler(RequestValidationError, invalid)
    app.add_exception_handler(Exception, internal)
    app.openapi = lambda: document(app)  # type: ignore[method-assign]
