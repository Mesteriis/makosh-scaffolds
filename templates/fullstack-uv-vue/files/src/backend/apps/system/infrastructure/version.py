"""The service's version, as its settings give it."""

from core.settings import Settings


class SettingsVersion:
    def __init__(self, settings: Settings) -> None:
        self._settings = settings

    def version(self) -> str:
        return self._settings.version
