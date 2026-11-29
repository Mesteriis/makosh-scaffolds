"""What the system context needs from the outside world."""

from typing import Protocol


class VersionSource(Protocol):
    def version(self) -> str: ...
{{#db}}


class DatabaseProbe(Protocol):
    async def reachable(self) -> bool: ...
{{/db}}
