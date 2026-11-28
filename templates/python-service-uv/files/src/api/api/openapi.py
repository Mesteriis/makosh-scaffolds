"""The OpenAPI document of the application, and where it is kept: `python -m api.openapi` writes it there."""

import json
from pathlib import Path
from typing import Any

from api.app import create_app

SPEC = Path(__file__).resolve().parents[3] / "specs" / "openapi" / "{{name}}.openapi.json"


def document() -> dict[str, Any]:
    return create_app().openapi()


def text() -> str:
    return json.dumps(document(), indent=2, ensure_ascii=False) + "\n"


if __name__ == "__main__":
    SPEC.parent.mkdir(parents=True, exist_ok=True)
    SPEC.write_text(text(), encoding="utf-8")
