"""The bot against aiogram's testing toolkit: a fake Telegram in memory, no network (aiogram[test], pytest-asyncio)."""

import pytest
from aiogram import Dispatcher
from aiogram.test import ChatState, UserActor

from runtime.bot.__main__ import main
from runtime.bot.router import GREETING, create_router
from runtime.bot.settings import BotSettings


@pytest.fixture
def bot_dispatcher() -> Dispatcher:
    dispatcher = Dispatcher()
    dispatcher.include_router(create_router())
    return dispatcher


async def test_start_greets(bot_user: UserActor, bot_chat: ChatState) -> None:
    await bot_user.send("/start")
    assert bot_chat.messages[-1].text == GREETING


async def test_health_answers_with_the_version(
    bot_user: UserActor, bot_chat: ChatState, monkeypatch: pytest.MonkeyPatch
) -> None:
    monkeypatch.setenv("APP_VERSION", "1.2.3")
    await bot_user.send("/health")
    assert bot_chat.messages[-1].text == "ok, version 1.2.3"


def test_the_bot_needs_its_token(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.delenv("BOT_TOKEN", raising=False)
    with pytest.raises(ValueError, match="BOT_TOKEN is not set"):
        BotSettings.from_env()


def test_without_its_token_the_bot_stops_with_the_reason(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.delenv("BOT_TOKEN", raising=False)
    with pytest.raises(SystemExit) as stopped:
        main()
    assert str(stopped.value.code).startswith("BOT_TOKEN is not set")


def test_a_token_of_the_wrong_form_is_refused_with_the_reason(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setenv("BOT_TOKEN", "not-a-token")
    with pytest.raises(ValueError, match="BOT_TOKEN is not a bot token"):
        BotSettings.from_env()
