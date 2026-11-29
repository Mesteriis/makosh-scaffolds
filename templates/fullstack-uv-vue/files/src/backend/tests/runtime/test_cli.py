import pytest

from runtime.cli import main


def test_version_prints_the_version(monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]) -> None:
    monkeypatch.setenv("APP_VERSION", "1.2.3")
    assert main(["version"]) == 0
    assert capsys.readouterr().out == "1.2.3\n"


def test_health_prints_the_answer_as_json(monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]) -> None:
    monkeypatch.setenv("APP_VERSION", "1.2.3")
    assert main(["health"]) == 0
    assert capsys.readouterr().out == '{"status":"ok","version":"1.2.3"}\n'


def test_a_command_is_needed() -> None:
    with pytest.raises(SystemExit) as stopped:
        main([])
    assert stopped.value.code == 2
