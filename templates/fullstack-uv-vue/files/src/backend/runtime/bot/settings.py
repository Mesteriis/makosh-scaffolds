"""The bot's own settings: its token, which only the bot needs; the API, the worker and the CLI start without it."""

import os
from dataclasses import dataclass
from typing import Self

from aiogram.utils.token import TokenValidationError, validate_token


@dataclass(frozen=True)
class BotSettings:
    token: str

    @classmethod
    def from_env(cls) -> Self:
        token = os.environ.get("BOT_TOKEN", "")
        if not token:
            raise ValueError("BOT_TOKEN is not set: the bot's token from @BotFather (compose reads it from .env)")
        try:
            validate_token(token)
        except TokenValidationError:
            raise ValueError("BOT_TOKEN is not a bot token: @BotFather gives one as <digits>:<letters>") from None
        return cls(token=token)
