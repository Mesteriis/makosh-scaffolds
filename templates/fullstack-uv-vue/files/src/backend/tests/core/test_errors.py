"""The API's error contract (docs/adr/0009): one body for every error of its routes, the codes in the OpenAPI document,
an operationId per route by its function's name; an unhandled error answers internal_error without its text."""

{{#telemetry}}
import json

{{/telemetry}}
import pytest
from fastapi import FastAPI
from fastapi.testclient import TestClient
from pydantic import BaseModel

import core.errors
from core.app import create_app
from core.errors import define
from core.errors.http import install, operation_id

INTERNAL = {"code": "internal_error", "message": "Something went wrong on our side.", "retryable": False}


def test_a_code_defined_twice_stops_the_import(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setattr(core.errors, "_DEFINED", {})
    define("tests_twice", 400, "Twice.", retryable=False)
    with pytest.raises(ValueError, match=r"^the error code tests_twice is defined twice$"):
        define("tests_twice", 400, "Twice.", retryable=False)


def test_the_operation_ids_are_the_routes_function_names() -> None:
    paths = TestClient(create_app()).get("/openapi.json").json()["paths"]
    assert sorted(operation["operationId"] for path in paths.values() for operation in path.values()) == [
{{#db}}
        "create_note",
{{/db}}
{{#jobs}}
        "create_report",
{{/jobs}}
        "health",
{{#db}}
        "list_notes",
{{/db}}
{{#jobs}}
        "read_report",
{{/jobs}}
    ]


def test_two_routes_of_one_name_stop_the_document() -> None:
    """A new route whose function has another one's name fails make check, instead of changing the client unseen."""
    app = FastAPI(generate_unique_id_function=operation_id)
    install(app)

    async def first() -> None:
        return None

    async def second() -> None:
        return None

    app.add_api_route("/a", first, name="same")
    app.add_api_route("/b", second, name="same")
    # FastAPI only warns of it.
    with (
        pytest.warns(UserWarning, match=r"^Duplicate Operation ID same"),
        pytest.raises(ValueError, match=r"^the operationId same is used by two routes$"),
    ):
        app.openapi()


def test_every_error_answer_is_an_api_error_with_a_known_code() -> None:
    document = TestClient(create_app()).get("/openapi.json").json()
    for path in document["paths"].values():
        for operation in path.values():
            for status, response in operation["responses"].items():
                if not status.startswith("2"):
                    assert response["content"]["application/json"]["schema"] == {
                        "$ref": "#/components/schemas/ApiError"
                    }
    schemas = document["components"]["schemas"]
    assert schemas["ApiError"]["properties"]["code"] == {"$ref": "#/components/schemas/ErrorCode"}
    assert schemas["ApiError"]["required"] == ["code", "message", "retryable"]
    assert "HTTPValidationError" not in schemas
    assert schemas["ErrorCode"]["enum"] == [
        "internal_error",
{{#jobs}}
        "job_failed",
        "jobs_unavailable",
{{/jobs}}
{{#db}}
        "notes_unavailable",
{{/db}}
{{#jobs}}
        "report_not_found",
{{/jobs}}
        "validation_failed",
    ]


def failing() -> FastAPI:
    app = create_app()

    @app.get("/boom")
    async def boom() -> None:
        raise RuntimeError("secret-text-of-the-exception")

    return app


{{^telemetry}}
def test_an_unhandled_error_answers_internal_error_without_its_text() -> None:
    answer = TestClient(failing(), raise_server_exceptions=False).get("/boom")
    assert (answer.status_code, answer.json()) == (500, INTERNAL)
    assert "secret-text" not in answer.text
{{/telemetry}}
{{#telemetry}}
def test_an_unhandled_error_answers_internal_error_with_the_request_id_its_log_line_has(
    capsys: pytest.CaptureFixture[str],
) -> None:
    """Starlette answers it outside the middleware: the id the client sent is in the body, the header and the log."""
    answer = TestClient(failing(), raise_server_exceptions=False).get("/boom", headers={"X-Request-ID": "req-boom-7"})
    assert (answer.status_code, answer.json()) == (500, {**INTERNAL, "request_id": "req-boom-7"})
    assert answer.headers["x-request-id"] == "req-boom-7"
    assert "secret-text" not in answer.text
    (line,) = [json.loads(item) for item in capsys.readouterr().err.splitlines() if '"unhandled RuntimeError"' in item]
    assert line["request_id"] == "req-boom-7"
{{/telemetry}}


class Sent(BaseModel):
    amount: int


def test_an_invalid_request_names_the_field_never_its_value() -> None:
    app = create_app()

    @app.post("/sent")
    async def sent(body: Sent) -> None:
        return None

    answer = TestClient(app).post("/sent", json={"amount": "value-not-shown"})
    body = answer.json()
{{#telemetry}}
    assert body.pop("request_id") == answer.headers["x-request-id"]
{{/telemetry}}
    assert (answer.status_code, body) == (
        422,
        {
            "code": "validation_failed",
            "message": "The request is not valid: see the details.",
            "retryable": False,
            "details": [
                {"field": "amount", "message": "Input should be a valid integer, unable to parse string as an integer"}
            ],
        },
    )
    assert "value-not-shown" not in answer.text
