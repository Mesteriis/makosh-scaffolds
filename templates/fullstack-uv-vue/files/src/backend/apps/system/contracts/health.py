"""The health answer: the contract the frontend reads (specs/openapi)."""

from typing import Literal

from pydantic import BaseModel


class Health(BaseModel):
    status: Literal["ok", "degraded"]
    version: str
