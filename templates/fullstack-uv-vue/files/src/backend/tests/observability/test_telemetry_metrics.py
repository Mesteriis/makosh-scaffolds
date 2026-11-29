"""GET /metrics: requests by route template, one series for every unknown path, the dependencies' health; not in the
OpenAPI document."""

{{#db}}
import pytest
{{/db}}
from fastapi.testclient import TestClient
from prometheus_client.parser import text_string_to_metric_families

from core.app import create_app

HEALTH = {"handler": "/api/v1/system/health", "method": "GET", "status": "2xx"}


def value(client: TestClient, name: str, labels: dict[str, str]) -> float | None:
    """A sample of what the app's /metrics says; None when there is no such series."""
    for family in text_string_to_metric_families(client.get("/metrics").text):
        for sample in family.samples:
            if sample.name == name and sample.labels == labels:
                return float(sample.value)
    return None


def series(client: TestClient) -> set[str]:
    return {
        line.split(" ")[0]
        for line in client.get("/metrics").text.splitlines()
        if line.startswith("http_requests_total{")
    }


def test_a_request_counts_once_under_its_route(untraced: None) -> None:
    client = TestClient(create_app())
    assert value(client, "http_requests_total", HEALTH) is None
    client.get("/api/v1/system/health")
    assert value(client, "http_requests_total", HEALTH) == 1.0
    assert "http_requests_total{" in client.get("/metrics").text


def test_unknown_paths_add_at_most_one_series(untraced: None) -> None:
    client = TestClient(create_app())
    client.get("/api/v1/system/health")
    before = series(client)
    for n in range(10):
        assert client.get(f"/no/such/path/{n}").status_code == 404
    assert len(series(client) - before) <= 1
    assert all("/no/such/path" not in line for line in series(client))


def test_metrics_are_not_part_of_the_api_contract(untraced: None) -> None:
    assert "/metrics" not in TestClient(create_app()).get("/openapi.json").json()["paths"]
{{#db}}


def test_the_database_gauge_follows_the_health_check(monkeypatch: pytest.MonkeyPatch, untraced: None) -> None:
    monkeypatch.delenv("DB_PASSWORD", raising=False)
    client = TestClient(create_app())
    client.get("/api/v1/system/health")
    assert value(client, "app_dependency_up", {"dependency": "database"}) == 0.0
{{/db}}
{{#jobs}}


def test_the_redis_gauge_follows_the_health_check(untraced: None) -> None:
    client = TestClient(create_app())
    client.get("/api/v1/system/health")
    assert value(client, "app_dependency_up", {"dependency": "redis"}) == 1.0
{{/jobs}}
