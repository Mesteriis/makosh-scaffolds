"""The bot against aiogram's testing toolkit: a fake Telegram in memory, no network (aiogram[test], pytest-asyncio)."""

import pytest
from aiogram import Dispatcher
from aiogram.test import ChatState, UserActor

from core.config import Settings
from runtime.bot import GREETING, create_router


@pytest.fixture
def bot_dispatcher() -> Dispatcher:
    dispatcher = Dispatcher()
    dispatcher.include_router(create_router())
    return dispatcher


async def test_start_greets(bot_user: UserActor, bot_chat: ChatState) -> None:
    await bot_user.send("/start")
    assert bot_chat.messages[-1].text == GREETING


async def test_text_comes_back(bot_user: UserActor, bot_chat: ChatState) -> None:
    await bot_user.send("ping")
    assert bot_chat.messages[-1].text == "ping"


def test_settings_need_the_token(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.delenv("BOT_TOKEN", raising=False)
    with pytest.raises(ValueError, match="BOT_TOKEN"):
        Settings.from_env()
