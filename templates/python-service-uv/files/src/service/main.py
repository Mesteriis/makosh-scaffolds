"""Entry point: reads the settings and runs the service until it is stopped."""

import asyncio
import logging

from core.config import Settings
from runtime.service import heartbeat


async def run(settings: Settings) -> None:
    # A task group: a failing task cancels the others and nothing is left running unseen.
    async with asyncio.TaskGroup() as tasks:
        tasks.create_task(heartbeat(settings.interval))


def main() -> None:
    logging.basicConfig(level=logging.INFO)
    asyncio.run(run(Settings.from_env()))


if __name__ == "__main__":
    main()
