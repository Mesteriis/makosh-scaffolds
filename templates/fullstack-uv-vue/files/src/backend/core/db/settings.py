"""The database's own settings, read when the engine is first needed, not when a process starts: a process that never
touches the database (cli version, the tests of make check) runs without them."""

import os
from dataclasses import dataclass
from typing import Self

from sqlalchemy import URL


class DatabaseNotConfiguredError(RuntimeError):
    """The settings the database needs are missing or wrong; the message says which."""


@dataclass(frozen=True)
class DatabaseSettings:
    host: str
    port: int
    user: str
    password: str
    name: str

    @classmethod
    def from_env(cls) -> Self:
        password = os.environ.get("DB_PASSWORD", "")
        if not password:
            raise DatabaseNotConfiguredError(
                "DB_PASSWORD is not set: the database's password, in the environment (compose: .env at the root)"
            )
        try:
            port = int(os.environ.get("DB_PORT") or 5432)
        except ValueError:
            raise DatabaseNotConfiguredError("DB_PORT must be a TCP port") from None
        if not 0 < port < 65536:
            raise DatabaseNotConfiguredError("DB_PORT must be a TCP port")
        return cls(
            host=os.environ.get("DB_HOST") or "127.0.0.1",
            port=port,
            user=os.environ.get("DB_USER") or "app",
            password=password,
            name=os.environ.get("DB_NAME") or "app",
        )

    def url(self) -> URL:
        """The address for SQLAlchemy, built from its parts: no address with a password is written anywhere."""
        return URL.create(
            "postgresql+asyncpg",
            username=self.user,
            password=self.password,
            host=self.host,
            port=self.port,
            database=self.name,
        )
