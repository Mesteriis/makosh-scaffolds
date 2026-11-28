"""The bot's handlers. A router joins one dispatcher only, so each dispatcher gets a new one from create_router()."""

from aiogram import F, Router
from aiogram.filters import CommandStart
from aiogram.types import Message

GREETING = "Hello! Send me any text and I will send it back."


def create_router() -> Router:
    router = Router(name="bot")

    @router.message(CommandStart())
    async def start(message: Message) -> None:
        await message.answer(GREETING)

    @router.message(F.text)
    async def echo(message: Message) -> None:
        await message.answer(message.text or "")

    return router
