import pytest
from fastapi.testclient import TestClient

from apps.system.application.services import read_health
from core.app import create_app
from core.settings import Settings


{{#db}}
def test_health_answers_degraded_with_the_version_without_the_database(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setenv("APP_VERSION", "1.2.3")
    monkeypatch.delenv("DB_PASSWORD", raising=False)
    response = TestClient(create_app()).get("/api/v1/system/health")
    assert response.status_code == 200
    assert response.json() == {"status": "degraded", "version": "1.2.3"}
{{/db}}
{{^db}}
def test_health_answers_ok_with_the_version(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setenv("APP_VERSION", "1.2.3")
    response = TestClient(create_app()).get("/api/v1/system/health")
    assert response.status_code == 200
    assert response.json() == {"status": "ok", "version": "1.2.3"}
{{/db}}


def test_the_use_case_takes_the_version_from_its_port() -> None:
    class Fixed:
        def version(self) -> str:
            return "9.9.9"

    assert read_health(Fixed()).model_dump() == {"status": "ok", "version": "9.9.9"}


def test_settings_refuse_a_port_out_of_range(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setenv("API_PORT", "70000")
    with pytest.raises(ValueError, match="API_PORT"):
        Settings.from_env()
