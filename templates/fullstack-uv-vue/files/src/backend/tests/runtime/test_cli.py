import pytest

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
