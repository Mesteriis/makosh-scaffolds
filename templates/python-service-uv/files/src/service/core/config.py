"""Settings read from the environment once, where the program starts; .env.example at the root lists the keys."""

import os
from dataclasses import dataclass
from typing import Self


@dataclass(frozen=True)
class Settings:
    interval: float = 30.0

    @classmethod
    def from_env(cls) -> Self:
        raw = os.environ.get("APP_INTERVAL", "")
        if not raw:
            return cls()
        interval = float(raw)
        if interval <= 0:
            raise ValueError("APP_INTERVAL must be a positive number of seconds")
        return cls(interval=interval)
