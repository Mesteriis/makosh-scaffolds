"""What never goes into a log line or a report, by literal inputs and outputs."""

import pytest

from core.observability.redact import known_secrets, scrub, scrub_text

# Built from parts: written whole, these would look like real credentials to anyone reading the template.
AT = "@"
USER_PASSWORD = "app:" + "s3cr3t-pw"
DSN_KEY = "0123456789abcdef"


@pytest.mark.parametrize(
    ("given", "left"),
    [
        ("postgresql+asyncpg://" + USER_PASSWORD + AT + "db:5432/app", "postgresql+asyncpg://***@db:5432/app"),
        ("redis://:" + "r3dis-pw" + AT + "redis:6379/0", "redis://***@redis:6379/0"),
        (
            "dsn https://" + DSN_KEY + AT + "sentry.example.invalid/42 used",
            "dsn https://***@sentry.example.invalid/42 used",
        ),
        ("token 1234567890:AAH-abcdefghijklmnopqrstuvwxyz_0123 in text", "token *** in text"),
        (
            "GET https://api.telegram.example.invalid/bot1234567890:AAH-abcdefghijklmnopqrstuvwxyz_0123/getMe",
            "GET https://api.telegram.example.invalid/bot***/getMe",
        ),
        ("https://example.invalid/path?x=1", "https://example.invalid/path?x=1"),
        ("version 1.2.3, port 6379", "version 1.2.3, port 6379"),
    ],
)
def test_credentials_in_text_are_masked(given: str, left: str) -> None:
    assert scrub_text(given) == left


def test_secret_like_keys_are_masked_at_any_depth() -> None:
    assert scrub(
        {
            "event": "x",
            "password": "p",
            "headers": {"Authorization": "Bearer t", "Accept": "*/*"},
            "items": [{"api_key": "k"}],
        }
    ) == {
        "event": "x",
        "password": "***",
        "headers": {"Authorization": "***", "Accept": "*/*"},
        "items": [{"api_key": "***"}],
    }
    assert scrub({"token": None, "secret": ""}) == {"token": None, "secret": ""}


def test_the_processes_own_secrets_are_masked_wherever_they_are(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setenv("DB_PASSWORD", "hunter22-db")
    monkeypatch.setenv("REDIS_PASSWORD", "abc")
    monkeypatch.delenv("BOT_TOKEN", raising=False)
    monkeypatch.delenv("SENTRY_DSN", raising=False)
    secrets = known_secrets()
    assert secrets == ("hunter22-db",)
    assert (
        scrub_text("connect failed: password hunter22-db rejected", secrets) == "connect failed: password *** rejected"
    )
