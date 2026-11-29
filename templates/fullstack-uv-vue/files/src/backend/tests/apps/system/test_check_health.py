{{#db}}
"""The health with the database: ok while it answers, degraded while it does not; the version either way."""
{{/db}}
{{^db}}
"""The health with the jobs' broker: ok while it answers, degraded while it does not; the version either way."""
{{/db}}

import asyncio

import pytest

from apps.system.application.services import check_health


class Version:
    def version(self) -> str:
        return "9.9.9"


class Database:
    def __init__(self, answers: bool) -> None:
        self.answers = answers

    async def reachable(self) -> bool:
        return self.answers


@pytest.mark.parametrize(("answers", "status"), [(True, "ok"), (False, "degraded")])
def test_the_status_follows_the_database(answers: bool, status: str) -> None:
    health = asyncio.run(check_health(Version(), Database(answers)))
    assert health.model_dump() == {"status": status, "version": "9.9.9"}
