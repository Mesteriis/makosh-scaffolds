from core.tasks import ping


def test_ping_runs_in_process() -> None:
    # apply() runs the task here, without a broker or a worker.
    assert ping.apply().get() == "pong"
