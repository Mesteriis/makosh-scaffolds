"""Checks the repository layout of docs/adr/0001-repository-layout.md over the files Git tracks or would add.

Prints each misplaced path with the rule it breaks and exits with 1; exits with 0 when every path fits. Ignored files
(.gitignore) are not looked at. Run it from anywhere inside the repository: `make layout`, part of `make check`.
"""

import subprocess
import sys
from pathlib import PurePosixPath

{{#variant=plain}}
APP = "service"
APP_ENTRIES = {"Makefile", "pyproject.toml", "uv.lock", "main.py", "core", "runtime", "tests"}
{{/variant}}
{{#variant=fastapi}}
APP = "api"
APP_ENTRIES = {"Makefile", "pyproject.toml", "uv.lock", "main.py", "core", "api", "tests"}
{{/variant}}
{{#variant=aiogram}}
APP = "bot"
APP_ENTRIES = {"Makefile", "pyproject.toml", "uv.lock", "main.py", "core", "runtime", "tests"}
{{/variant}}

ROOT_FILES = {
    ".editorconfig", ".env.example", ".gitattributes", ".gitignore", ".pre-commit-config.yaml", "AGENTS.md",
    "CHANGELOG.md", "CLAUDE.md", "CODE_OF_CONDUCT.md", "CONTRIBUTING.md", "LICENSE", "Makefile", "README.md",
    "README.ru.md", "SECURITY.md", "THIRD_PARTY_NOTICES.md",
    # CI of the forge the project lives on.
    ".gitlab-ci.yml", "azure-pipelines.yml",
}
ROOT_FOLDERS = {"docs", "docker", "scripts", "specs", "src", ".github", ".gitea"}


def misplaced(path: str) -> str | None:
    """The rule a path breaks, or None when it fits the layout."""
    parts = PurePosixPath(path).parts
    if len(parts) == 1:
        return None if parts[0] in ROOT_FILES else "the root holds only the project's own files; code goes to src/" + APP + "/"
    top = parts[0]
    if top not in ROOT_FOLDERS:
        return "no folder " + top + "/ in the layout"
    if top == "src":
        if parts[1] != APP:
            return "src/ holds the application only, in src/" + APP + "/"
        if len(parts) == 2 or parts[2] not in APP_ENTRIES:
            return "src/" + APP + "/ holds " + ", ".join(sorted(APP_ENTRIES))
        return None
    if path.endswith(".py") and top != "scripts":
        return "Python code lives in src/" + APP + "/ or scripts/"
    return None


def tracked() -> list[str]:
    root = subprocess.run(["git", "rev-parse", "--show-toplevel"], capture_output=True, text=True, check=False)
    if root.returncode != 0:
        sys.exit("check_repo_structure: run it inside the project's Git repository")
    listed = subprocess.run(
        ["git", "ls-files", "-z", "--cached", "--others", "--exclude-standard"],
        cwd=root.stdout.strip(),
        capture_output=True,
        check=True,
    )
    return [name.decode() for name in listed.stdout.split(b"\0") if name]


def main() -> int:
    problems = [(path, rule) for path in tracked() if (rule := misplaced(path))]
    for path, rule in problems:
        print(f"{path}: {rule}", file=sys.stderr)
    return 1 if problems else 0


if __name__ == "__main__":
    sys.exit(main())
