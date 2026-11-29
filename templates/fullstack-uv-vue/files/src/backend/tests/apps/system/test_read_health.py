import pytest

from apps.system.application.services import read_health
from apps.system.infrastructure.version import SettingsVersion
from core.settings import Settings


def test_the_use_case_takes_the_version_from_its_port() -> None:
    class Fixed:
        def version(self) -> str:
            return "9.9.9"

    assert read_health(Fixed()).model_dump() == {"status": "ok", "version": "9.9.9"}


def test_the_version_comes_from_the_environment(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setenv("APP_VERSION", "1.2.3")
    assert read_health(SettingsVersion(Settings.from_env())).version == "1.2.3"
