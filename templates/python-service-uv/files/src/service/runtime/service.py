"""The service's work: here a heartbeat, to be replaced by the real loop."""

import asyncio
import logging

log = logging.getLogger(__name__)


async def heartbeat(interval: float, *, beats: int | None = None) -> int:
    """Logs every interval; stops after beats when given (tests), else runs until cancelled."""
    count = 0
    while beats is None or count < beats:
        await asyncio.sleep(interval)
        count += 1
        log.info("alive (%d)", count)
    return count
