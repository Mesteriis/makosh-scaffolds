"""Settings read from the environment once, where the program starts; .env.example at the root lists the keys."""

import os
from dataclasses import dataclass
from typing import Self


@dataclass(frozen=True)
class Settings:
    token: str

    @classmethod
    def from_env(cls) -> Self:
        token = os.environ.get("BOT_TOKEN", "")
        if not token:
            raise ValueError("BOT_TOKEN must be set: the bot's token from @BotFather")
        return cls(token=token)
