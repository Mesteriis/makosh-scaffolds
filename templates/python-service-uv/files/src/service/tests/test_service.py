import asyncio

import pytest

from core.config import Settings
from runtime.service import heartbeat


def test_heartbeat_stops_after_the_given_beats() -> None:
    assert asyncio.run(heartbeat(0, beats=3)) == 3


def test_settings_refuse_a_non_positive_interval(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setenv("APP_INTERVAL", "0")
    with pytest.raises(ValueError, match="APP_INTERVAL"):
        Settings.from_env()
