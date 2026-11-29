"""The database's settings, tables and migrations without a database, as in make check."""

from pathlib import Path

import pytest
from alembic.config import Config
from alembic.script import ScriptDirectory

import apps.notes.infrastructure.tables  # noqa: F401  (registers the notes' table)
from core.db.base import Base
from core.db.settings import DatabaseNotConfiguredError, DatabaseSettings

BACKEND = Path(__file__).resolve().parents[2]


def test_the_address_is_built_from_its_parts(monkeypatch: pytest.MonkeyPatch) -> None:
    for key, value in {
        "DB_HOST": "db.internal",
        "DB_PORT": "6543",
        "DB_USER": "u",
        "DB_PASSWORD": "p",
        "DB_NAME": "n",
    }.items():
        monkeypatch.setenv(key, value)
    url = DatabaseSettings.from_env().url()
    assert (url.drivername, url.host, url.port, url.username, url.password, url.database) == (
        "postgresql+asyncpg",
        "db.internal",
        6543,
        "u",
        "p",
        "n",
    )


def test_the_defaults_are_the_local_database(monkeypatch: pytest.MonkeyPatch) -> None:
    for key in ("DB_HOST", "DB_PORT", "DB_USER", "DB_NAME"):
        monkeypatch.delenv(key, raising=False)
    monkeypatch.setenv("DB_PASSWORD", "p")
    settings = DatabaseSettings.from_env()
    assert (settings.host, settings.port, settings.user, settings.name) == ("127.0.0.1", 5432, "app", "app")


def test_without_a_password_the_reason_is_given(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.delenv("DB_PASSWORD", raising=False)
    with pytest.raises(DatabaseNotConfiguredError, match=r"^DB_PASSWORD is not set"):
        DatabaseSettings.from_env()


@pytest.mark.parametrize("port", ["0", "65536", "db"])
def test_the_port_is_checked(monkeypatch: pytest.MonkeyPatch, port: str) -> None:
    monkeypatch.setenv("DB_PASSWORD", "p")
    monkeypatch.setenv("DB_PORT", port)
    with pytest.raises(DatabaseNotConfiguredError, match="DB_PORT must be a TCP port"):
        DatabaseSettings.from_env()


def test_the_tables_take_their_constraint_names_from_the_convention() -> None:
    notes = Base.metadata.tables["notes"]
    assert notes.primary_key.name == "pk_notes"


def test_the_migrations_have_one_head() -> None:
    heads = ScriptDirectory.from_config(Config(str(BACKEND / "alembic.ini"))).get_heads()
    assert heads == ["0001"]
