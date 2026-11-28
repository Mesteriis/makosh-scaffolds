"""Entry point: reads the settings and runs the bot by long polling."""

import asyncio
import logging

from aiogram import Bot, Dispatcher

from core.config import Settings
from runtime.bot import create_router


async def run(settings: Settings) -> None:
    dispatcher = Dispatcher()
    dispatcher.include_router(create_router())
    async with Bot(token=settings.token) as bot:
        await dispatcher.start_polling(bot)


def main() -> None:
    logging.basicConfig(level=logging.INFO)
    asyncio.run(run(Settings.from_env()))


if __name__ == "__main__":
    main()
