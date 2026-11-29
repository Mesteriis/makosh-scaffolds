import pytest

{{#jobs}}
import runtime.jobs  # noqa: F401  registers report_health with the process's broker
from apps.system.contracts.report import JobsUnavailableError
from apps.system.infrastructure.jobs import BrokerJobQueue
{{/jobs}}
from runtime.cli import main
{{#db}}


@pytest.fixture(autouse=True)
def no_database(monkeypatch: pytest.MonkeyPatch) -> None:
    """make check runs without a database: what needs it says so."""
    monkeypatch.delenv("DB_PASSWORD", raising=False)
{{/db}}


def test_version_prints_the_version(monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]) -> None:
    monkeypatch.setenv("APP_VERSION", "1.2.3")
    assert main(["version"]) == 0
    assert capsys.readouterr().out == "1.2.3\n"


def test_health_prints_the_answer_as_json(monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]) -> None:
    monkeypatch.setenv("APP_VERSION", "1.2.3")
    assert main(["health"]) == 0
{{#db}}
    assert capsys.readouterr().out == '{"status":"degraded","version":"1.2.3"}\n'
{{/db}}
{{^db}}
    assert capsys.readouterr().out == '{"status":"ok","version":"1.2.3"}\n'
{{/db}}


def test_a_command_is_needed() -> None:
    with pytest.raises(SystemExit) as stopped:
        main([])
    assert stopped.value.code == 2
{{#db}}


def test_notes_without_the_database_say_why_and_exit_with_1(capsys: pytest.CaptureFixture[str]) -> None:
    assert main(["notes", "list"]) == 1
    assert capsys.readouterr().err.startswith("notes unavailable: DB_PASSWORD is not set")


def test_an_empty_note_is_refused() -> None:
    assert main(["notes", "add", ""]) == 2
{{/db}}
{{#jobs}}


def test_jobs_report_prints_the_tasks_id(capsys: pytest.CaptureFixture[str]) -> None:
    assert main(["jobs", "report"]) == 0
    assert len(capsys.readouterr().out.strip()) == 32


def test_jobs_report_waits_for_the_report(monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]) -> None:
    monkeypatch.setenv("APP_VERSION", "1.2.3")
    assert main(["jobs", "report", "--wait"]) == 0
    queued, report = capsys.readouterr().out.splitlines()
    assert queued.startswith("queued ")
    assert '"version":"1.2.3"' in report


def test_a_result_that_is_not_there_names_the_three_reasons(capsys: pytest.CaptureFixture[str]) -> None:
    assert main(["jobs", "result", "nope"]) == 1
    assert (
        capsys.readouterr().err == "no result for task nope: not finished, expired (results live 3600 s) or unknown\n"
    )


def test_without_the_broker_jobs_say_why_and_exit_with_1(
    monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
) -> None:
    monkeypatch.setenv("REDIS_PORT", "abc")
    assert main(["jobs", "report"]) == 1
    assert capsys.readouterr().err == "REDIS_PORT must be a whole number from 1 to 65535\n"


def test_when_redis_does_not_take_the_job_jobs_say_why(
    monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
) -> None:
    async def unreachable(_: object) -> str:
        raise JobsUnavailableError("redis unreachable at 127.0.0.1:6379 (ConnectionError)")

    monkeypatch.setattr(BrokerJobQueue, "report", unreachable)
    assert main(["jobs", "report"]) == 1
    assert capsys.readouterr().err == "jobs unavailable: redis unreachable at 127.0.0.1:6379 (ConnectionError)\n"
{{/jobs}}
