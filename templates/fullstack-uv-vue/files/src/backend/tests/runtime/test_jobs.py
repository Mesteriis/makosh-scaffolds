"""report_health: what it reports, its schedule and its labels (docs/adr/0007)."""

import asyncio
from datetime import timedelta

import pytest

from apps.system.contracts.report import REPORT_HEALTH
from runtime.jobs import interval_from_env, report_health, report_health_task


def test_the_report_is_the_health(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setenv("APP_VERSION", "1.2.3")
{{#db}}
    monkeypatch.delenv("DB_PASSWORD", raising=False)
    report = asyncio.run(report_health())
    assert report["status"] == "degraded"
    assert report["notes"] is None
    assert report["notes_unavailable"].startswith("DB_PASSWORD is not set")
{{/db}}
{{^db}}
    assert asyncio.run(report_health()) == {"status": "ok", "version": "1.2.3"}
{{/db}}


def test_the_task_is_scheduled_every_worker_interval_and_retried() -> None:
    labels = report_health_task.labels
    assert report_health_task.task_name == REPORT_HEALTH == "system.report_health"
    assert labels["schedule"] == [{"interval": timedelta(seconds=60)}]
    assert (labels["retry_on_error"], labels["timeout"]) == (True, 30)


@pytest.mark.parametrize("value", ["0", "0.5", "-1", "nan", "86401", "abc"])
def test_the_interval_is_checked(monkeypatch: pytest.MonkeyPatch, value: str) -> None:
    monkeypatch.setenv("WORKER_INTERVAL", value)
    with pytest.raises(ValueError, match=r"^WORKER_INTERVAL must be a number of seconds from 1 to 86400$"):
        interval_from_env()


def test_the_interval_reads_seconds(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setenv("WORKER_INTERVAL", "1.5")
    assert interval_from_env() == 1.5
