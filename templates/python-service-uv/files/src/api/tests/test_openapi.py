"""The contract in specs/ and the application agree: change both, or run `make openapi` after changing the API."""

from api.openapi import SPEC, text


def test_the_kept_openapi_document_is_the_applications() -> None:
    assert SPEC.read_text(encoding="utf-8") == text()
