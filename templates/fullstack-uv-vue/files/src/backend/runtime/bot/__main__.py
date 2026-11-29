"""Runs the bot by long polling: `python -m runtime.bot`. Without BOT_TOKEN it stops at once with the reason, code 1."""

import asyncio
{{^telemetry}}
import logging
{{/telemetry}}
import sys
{{#telemetry}}
from collections.abc import Awaitable, Callable
from typing import Any
{{/telemetry}}

from aiogram import Bot, Dispatcher
{{#telemetry}}
from aiogram.types import TelegramObject, Update
{{/telemetry}}

{{#db}}
from core.db.session import dispose
{{/db}}
{{#jobs}}
from core.jobs.broker import close
from core.jobs.settings import JobsSettings
{{/jobs}}
{{#telemetry}}
from core.observability.context import bound
from core.observability.setup import setup_observability, shutdown_observability
{{/telemetry}}
from runtime.bot.router import create_router
from runtime.bot.settings import BotSettings


{{#telemetry}}
async def with_update_id(
    handler: Callable[[TelegramObject, dict[str, Any]], Awaitable[Any]], event: TelegramObject, data: dict[str, Any]
) -> Any:
    """Each update's handling has its own request id, update-<id>, in its log lines and the jobs it queues."""
    if not isinstance(event, Update):
        return await handler(event, data)
    with bound(request=f"update-{event.update_id}"):
        return await handler(event, data)


{{/telemetry}}
async def run(settings: BotSettings) -> None:
    dispatcher = Dispatcher()
{{#telemetry}}
    dispatcher.update.outer_middleware(with_update_id)
{{/telemetry}}
    dispatcher.include_router(create_router())
{{#db}}
    # The engine is made on the first message that needs it and closed when polling stops.
    dispatcher.shutdown.register(dispose)
{{/db}}
{{#jobs}}
    # The jobs' broker is made on the first /report and closed when polling stops.
    dispatcher.shutdown.register(close)
{{/jobs}}
{{#telemetry}}
    # The telemetry last, within its budget, when polling stops.
    dispatcher.shutdown.register(shutdown_observability)
{{/telemetry}}
    async with Bot(token=settings.token) as bot:
        await dispatcher.start_polling(bot)


def main() -> None:
    try:
        settings = BotSettings.from_env()
{{#jobs}}
        JobsSettings.from_env()
{{/jobs}}
    except ValueError as error:
        sys.exit(str(error))
{{^telemetry}}
    logging.basicConfig(level=logging.INFO)
{{/telemetry}}
{{#telemetry}}
    try:
        setup_observability("bot")
    except ValueError as error:
        sys.exit(str(error))
{{/telemetry}}
    asyncio.run(run(settings))


if __name__ == "__main__":
    main()
