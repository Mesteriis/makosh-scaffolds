"""Entry point: reads the settings and serves the API."""

import uvicorn

from core.settings import Settings


def main() -> None:
    settings = Settings.from_env()
    uvicorn.run("core.app:create_app", factory=True, host=settings.host, port=settings.port)


if __name__ == "__main__":
    main()
