{{#frontend}}
"""The health answer: the contract the frontend reads (specs/openapi)."""
{{/frontend}}
{{^frontend}}
"""The health answer: what the entry points give back for the health use case."""
{{/frontend}}

from typing import Literal

from pydantic import BaseModel


class Health(BaseModel):
    status: Literal["ok", "degraded"]
    version: str
