"""Checks the repository layout of docs/adr/0001-repository-layout.md over the files Git tracks or would add.

{{#frontend}}
The backend's service root (docs/adr/0002) and the frontend's layers (docs/adr/0004) are checked too; the direction of
imports is checked by their own tests and linters. Prints each misplaced path with the rule it breaks and exits with 1;
{{/frontend}}
{{^frontend}}
The backend's service root (docs/adr/0002) is checked too; the direction of imports is checked by its own test. Prints
each misplaced path with the rule it breaks and exits with 1;
{{/frontend}}
exits with 0 when every path fits. Ignored files (.gitignore) are not looked at. `make layout`, part of `make check`.
"""

import re
import subprocess
import sys
from pathlib import Path, PurePosixPath

ROOT_FILES = {
    ".editorconfig", ".env.example", ".gitattributes", ".gitignore", ".pre-commit-config.yaml", "AGENTS.md",
    "CHANGELOG.md", "CLAUDE.md", "CODE_OF_CONDUCT.md", "CONTRIBUTING.md", "LICENSE", "Makefile", "README.md",
    "README.ru.md", "SECURITY.md", "THIRD_PARTY_NOTICES.md",
    # CI of the forge the project lives on.
    ".gitlab-ci.yml", "azure-pipelines.yml",
}
ROOT_FOLDERS = {"docs", "docker", "scripts", "specs", "src", "tests", ".github", ".gitea"}
BACKEND_FILES = {"Makefile", "pyproject.toml", "uv.lock", "main.py"}
BACKEND_PACKAGES = {"api", "apps", "core", "runtime", "tests"}
CONTEXT_LAYERS = {"api", "application", "contracts", "domain", "infrastructure"}
FRONTEND_FILES = {"Makefile", "package.json", "package-lock.json", "index.html", "env.d.ts", "tsconfig.json",
                  "vite.config.ts", "eslint.config.js"}
FRONTEND_LAYERS = {"app", "pages", "widgets", "features", "entities", "shared"}
SLICED = {"pages", "widgets", "features", "entities"}
SPECIFIER = re.compile(r"""(?:\bfrom\s*|\bimport\s*\(\s*|\bimport\s+)["']([^"']+)["']""")
{{^http}}
# Without the HTTP API the backend has no api/ package and no main.py (docs/adr/0002).
BACKEND_FILES = BACKEND_FILES - {"main.py"}
BACKEND_PACKAGES = BACKEND_PACKAGES - {"api"}
{{/http}}
{{#db}}
# The database's migrations and Alembic's configuration live with the backend (docs/adr/0006).
BACKEND_FILES = BACKEND_FILES | {"alembic.ini"}
BACKEND_PACKAGES = BACKEND_PACKAGES | {"migrations"}
{{/db}}
{{#contract}}
# The API client's generator settings, next to the frontend's configs (docs/adr/0009).
FRONTEND_FILES = FRONTEND_FILES | {"openapi-ts.config.ts"}
{{/contract}}


def backend(parts: tuple[str, ...]) -> str | None:
    if len(parts) == 1:
        return None if parts[0] in BACKEND_FILES else "src/backend/ holds " + ", ".join(sorted(BACKEND_FILES | BACKEND_PACKAGES))
    if parts[0] not in BACKEND_PACKAGES:
{{#http}}
{{^db}}
        return "the backend's root is api/, apps/, core/, runtime/ and tests/"
{{/db}}
{{#db}}
        return "the backend's root is api/, apps/, core/, migrations/, runtime/ and tests/"
{{/db}}
{{/http}}
{{^http}}
{{^db}}
        return "the backend's root is apps/, core/, runtime/ and tests/; api/ comes with an HTTP API"
{{/db}}
{{#db}}
        return "the backend's root is apps/, core/, migrations/, runtime/ and tests/; api/ comes with an HTTP API"
{{/db}}
{{/http}}
    if parts[0] == "apps" and len(parts) == 2 and parts[1] != "__init__.py":
        return "apps/ holds bounded contexts, each a folder; no module of its own"
    if parts[0] == "apps" and len(parts) > 2 and parts[2] not in CONTEXT_LAYERS and parts[2] != "__init__.py":
        return "a context in apps/ holds " + ", ".join(sorted(CONTEXT_LAYERS))
    return None


def frontend(parts: tuple[str, ...]) -> str | None:
    if len(parts) == 1:
        return None if parts[0] in FRONTEND_FILES else "src/frontend/ holds its configs, tests/, public/ and the FSD layers"
    if parts[0] == "tests":
        return None if parts[-1].endswith(".spec.ts") else "src/frontend/tests/ holds *.spec.ts files"
    if parts[0] == "public":
        return None
    if parts[0] not in FRONTEND_LAYERS:
        return "no layer " + parts[0] + "/ in Feature-Sliced Design (" + ", ".join(sorted(FRONTEND_LAYERS)) + ")"
    if parts[0] in SLICED and len(parts) == 2:
        return parts[0] + "/ holds slices, each a folder with its index.ts"
    return None


def slice_rule(file: str, specifier: str) -> str | None:
    """Why a frontend import breaks the slices' rule, or None: from outside a slice only through its index.ts
    ("@/<layer>/<slice>"), and no slice of a layer imports another of the same layer. (Layer direction is ESLint's.)"""
    own = re.match(r"^src/frontend/([^/]+)/([^/]+)/", file)
    target = re.match(r"^@/([^/]+)/([^/]+)(/.+)?$", specifier)
    if not target or target[1] not in SLICED:
        return None
    if own and own[1] == target[1] and own[2] == target[2]:
        return None
    if own and own[1] == target[1]:
        return f"slices of {target[1]}/ do not import each other ({own[2]} imports {target[2]})"
    if target[3]:
        return f"import {target[1]}/{target[2]} through its index.ts: @/{target[1]}/{target[2]}"
    return None


def misplaced(path: str) -> str | None:
    """The rule a path breaks, or None when it fits the layout."""
    parts = PurePosixPath(path).parts
    if len(parts) == 1:
        return None if parts[0] in ROOT_FILES else "the root holds only the project's own files; code goes to src/"
    top = parts[0]
    if top not in ROOT_FOLDERS:
        return "no folder " + top + "/ in the layout"
    if top == "src":
        if parts[1] == "backend":
            return backend(parts[2:]) if len(parts) > 2 else None
{{#frontend}}
        if parts[1] == "frontend":
            return frontend(parts[2:]) if len(parts) > 2 else None
        return "src/ holds src/backend/ and src/frontend/"
{{/frontend}}
{{^frontend}}
        return "src/ holds src/backend/ only; src/frontend/ comes with a web frontend"
{{/frontend}}
    if top == "tests" and (len(parts) < 3 or parts[1] not in {"contract", "e2e"}):
        return "tests/ at the root holds contract/ and e2e/ tests between the applications"
    if path.endswith((".py", ".ts", ".vue")) and top not in {"scripts", "tests"}:
{{#frontend}}
        return "code lives in src/backend/, src/frontend/, scripts/ or tests/"
{{/frontend}}
{{^frontend}}
        return "code lives in src/backend/, scripts/ or tests/"
{{/frontend}}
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
    paths = tracked()
    problems = [(path, rule) for path in paths if (rule := misplaced(path))]
    # Every slice of the frontend's sliced layers is used through its index.ts.
    slices = {"/".join(PurePosixPath(path).parts[:4]) for path in paths
              if len(PurePosixPath(path).parts) > 4 and path.startswith("src/frontend/") and PurePosixPath(path).parts[2] in SLICED}
    problems += [(slice_, "a slice is used through its index.ts, which is missing") for slice_ in sorted(slices)
                 if slice_ + "/index.ts" not in paths]
    top = Path(subprocess.run(["git", "rev-parse", "--show-toplevel"], capture_output=True, text=True, check=True).stdout.strip())
    for file in paths:
        if re.match(r"^src/frontend/.+\.(ts|vue)$", file) and not file.startswith("src/frontend/tests/") and (top / file).is_file():
            for specifier in SPECIFIER.findall((top / file).read_text(encoding="utf-8")):
                if rule := slice_rule(file, specifier):
                    problems.append((file, rule))
    for path, rule in problems:
        print(f"{path}: {rule}", file=sys.stderr)
    return 1 if problems else 0


if __name__ == "__main__":
    sys.exit(main())
