"""Entry point: reads the settings and serves the API."""

import uvicorn

from core.config import Settings


def main() -> None:
    settings = Settings.from_env()
    uvicorn.run("api.app:create_app", factory=True, host=settings.host, port=settings.port)


if __name__ == "__main__":
    main()
