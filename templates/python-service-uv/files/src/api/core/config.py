"""Settings read from the environment once, where the program starts; .env.example at the root lists the keys."""

import os
from dataclasses import dataclass
from typing import Self


@dataclass(frozen=True)
class Settings:
    host: str = "127.0.0.1"
    port: int = 8000

    @classmethod
    def from_env(cls) -> Self:
        port = int(os.environ.get("APP_PORT") or 8000)
        if not 0 < port < 65536:
            raise ValueError("APP_PORT must be a TCP port")
        return cls(host=os.environ.get("APP_HOST") or "127.0.0.1", port=port)
