"""The command line: `python -m runtime.cli version` prints the version, `health` the health use case's answer."""

import argparse
import sys
from collections.abc import Sequence

from apps.system.application.services import read_health
from apps.system.infrastructure.version import SettingsVersion
from core.settings import Settings


def main(argv: Sequence[str] | None = None) -> int:
    parser = argparse.ArgumentParser(prog="python -m runtime.cli")
    commands = parser.add_subparsers(dest="command", required=True)
    commands.add_parser("version", help="print the version")
    commands.add_parser("health", help="print the health answer as JSON")
    arguments = parser.parse_args(argv)
    settings = Settings.from_env()
    if arguments.command == "version":
        print(settings.version)
    else:
        print(read_health(SettingsVersion(settings)).model_dump_json())
    return 0


if __name__ == "__main__":
    sys.exit(main())
