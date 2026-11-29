"""The bot's handlers: /start greets, /health answers with the system context's health. A router joins one dispatcher
only, so each dispatcher gets a new one from create_router()."""

from aiogram import Router
from aiogram.filters import Command, CommandStart
from aiogram.types import Message

from apps.system.application.services import read_health
from apps.system.infrastructure.version import SettingsVersion
from core.settings import Settings

GREETING = "Hello! Send /health to see how the service is."


def create_router() -> Router:
    router = Router(name="bot")

    @router.message(CommandStart())
    async def start(message: Message) -> None:
        await message.answer(GREETING)

    @router.message(Command("health"))
    async def health(message: Message) -> None:
        answer = read_health(SettingsVersion(Settings.from_env()))
        await message.answer(f"{answer.status}, version {answer.version}")

    return router
