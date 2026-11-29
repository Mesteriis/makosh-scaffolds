"""Runs the bot by long polling: `python -m runtime.bot`. Without BOT_TOKEN it stops at once with the reason, code 1."""

import asyncio
import logging
import sys

from aiogram import Bot, Dispatcher

from runtime.bot.router import create_router
from runtime.bot.settings import BotSettings


async def run(settings: BotSettings) -> None:
    dispatcher = Dispatcher()
    dispatcher.include_router(create_router())
    async with Bot(token=settings.token) as bot:
        await dispatcher.start_polling(bot)


def main() -> None:
    try:
        settings = BotSettings.from_env()
    except ValueError as error:
        sys.exit(str(error))
    logging.basicConfig(level=logging.INFO)
    asyncio.run(run(settings))


if __name__ == "__main__":
    main()
