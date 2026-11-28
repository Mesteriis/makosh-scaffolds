"""Checks the layout of docs/adr/0001-repository-layout.md over the files Git tracks or would add, and what HACS and
Home Assistant read before they run the code: the manifest, hacs.json, the translations and the brand icon.

Prints each problem with the rule it breaks and exits with 1; exits with 0 when everything fits. Ignored files
(.gitignore) are not looked at. `make layout`, part of `make check`.
"""

import json
import re
import subprocess
import sys
from pathlib import Path, PurePosixPath
from typing import Any

ROOT_FILES = {
    ".editorconfig",
    ".env.example",
    ".gitattributes",
    ".gitignore",
    ".pre-commit-config.yaml",
    "AGENTS.md",
    "CHANGELOG.md",
    "CLAUDE.md",
    "CODE_OF_CONDUCT.md",
    "CONTRIBUTING.md",
    "LICENSE",
    "Makefile",
    "README.md",
    "README.ru.md",
    "SECURITY.md",
    "THIRD_PARTY_NOTICES.md",
    "hacs.json",
    "pyproject.toml",
    "uv.lock",
    # uv python pin writes it.
    ".python-version",
    # CI of the forge the project lives on.
    ".gitlab-ci.yml",
    "azure-pipelines.yml",
}
ROOT_FOLDERS = {"custom_components", "docs", "scripts", "specs", "tests", ".github", ".gitea"}
DOMAIN = re.compile(r"^[a-z][a-z0-9_]*$")
# Keys HACS needs in a custom integration's manifest (hacs.xyz, "Integration"), beside what Home Assistant reads.
MANIFEST_KEYS = {"domain", "name", "codeowners", "documentation", "issue_tracker", "version"}
# hacs.json's keys (hacs.xyz, "General"): name is required, the rest are optional.
HACS_KEYS = {
    "name",
    "content_in_root",
    "zip_release",
    "filename",
    "hide_default_branch",
    "country",
    "homeassistant",
    "hacs",
    "persistent_directory",
}


def misplaced(path: str) -> str | None:
    """The layout rule a path breaks, or None when it fits."""
    parts = PurePosixPath(path).parts
    if len(parts) == 1:
        return (
            None
            if parts[0] in ROOT_FILES
            else "the root holds only the project's own files; code goes to custom_components/"
        )
    if parts[0] not in ROOT_FOLDERS:
        return "no folder " + parts[0] + "/ in the layout"
    if parts[0] == "custom_components" and len(parts) == 2:
        return "custom_components/ holds the integration's folder, no file of its own"
    if path.endswith(".py") and parts[0] not in {"custom_components", "scripts", "tests"}:
        return "code lives in custom_components/, scripts/ or tests/"
    return None


def keys(value: Any, prefix: str = "") -> set[str]:
    """Every key path of a translation file, such as config.step.user.title."""
    if not isinstance(value, dict):
        return {prefix}
    return set().union(*(keys(child, prefix + "." + key if prefix else key) for key, child in value.items())) or {
        prefix
    }


def read_json(top: Path, path: str, problems: list[tuple[str, str]]) -> dict[str, Any] | None:
    """The file's JSON object, or None with the problem noted: these files are all objects."""
    try:
        data = json.loads((top / path).read_text(encoding="utf-8"))
    except (OSError, ValueError) as error:
        problems.append((path, "not valid JSON: " + str(error)))
        return None
    if not isinstance(data, dict):
        problems.append((path, "not a JSON object"))
        return None
    return data


def integration(top: Path, paths: list[str], problems: list[tuple[str, str]]) -> None:
    """One integration in custom_components/, and the files HACS and Home Assistant read in it."""
    folders = sorted(
        {
            PurePosixPath(p).parts[1]
            for p in paths
            if p.startswith("custom_components/") and len(PurePosixPath(p).parts) > 2
        }
    )
    if len(folders) != 1:
        problems.append(
            ("custom_components", f"HACS takes one integration from custom_components/, found {len(folders)}")
        )
        return
    domain = folders[0]
    base = "custom_components/" + domain
    if not DOMAIN.match(domain):
        problems.append((base, "an integration's domain is lowercase letters, digits and underscores"))
    for needed in ("__init__.py", "manifest.json", "brand/icon.png", "translations/en.json"):
        if base + "/" + needed not in paths:
            problems.append(
                (
                    base + "/" + needed,
                    "missing: "
                    + {
                        "__init__.py": "Home Assistant imports the integration from it",
                        "manifest.json": "Home Assistant and HACS read the integration from it",
                        "brand/icon.png": "HACS and Home Assistant show this icon (Home Assistant 2026.3 or newer)",
                        "translations/en.json": "the config flow's texts come from it",
                    }[needed],
                )
            )
    if base + "/manifest.json" in paths:
        manifest = read_json(top, base + "/manifest.json", problems)
        if manifest is not None:
            if missing := sorted(MANIFEST_KEYS - manifest.keys()):
                problems.append((base + "/manifest.json", "HACS needs " + ", ".join(missing)))
            if manifest.get("domain") != domain:
                problems.append(
                    (base + "/manifest.json", f"domain is {manifest.get('domain')!r}, its folder is {domain!r}")
                )
    if base + "/translations/en.json" in paths:
        english = read_json(top, base + "/translations/en.json", problems)
        others = (p for p in paths if re.fullmatch(re.escape(base) + r"/translations/[^/]+\.json", p))
        for path in sorted(p for p in others if not p.endswith("/en.json")):
            other = read_json(top, path, problems)
            if english is not None and other is not None and keys(other) != keys(english):
                differ = sorted(keys(other) ^ keys(english))
                problems.append((path, "has other keys than translations/en.json: " + ", ".join(differ[:5])))


def hacs(top: Path, paths: list[str], problems: list[tuple[str, str]]) -> None:
    if "hacs.json" not in paths:
        problems.append(("hacs.json", "missing: HACS reads the repository's name from it"))
        return
    data = read_json(top, "hacs.json", problems)
    if data is None:
        return
    if not isinstance(data.get("name"), str) or not data["name"].strip():
        problems.append(("hacs.json", "name is required"))
    if unknown := sorted(data.keys() - HACS_KEYS):
        problems.append(("hacs.json", "HACS knows no key " + ", ".join(unknown)))


def tracked() -> tuple[Path, list[str]]:
    root = subprocess.run(["git", "rev-parse", "--show-toplevel"], capture_output=True, text=True, check=False)
    if root.returncode != 0:
        sys.exit("check_repo_structure: run it inside the project's Git repository")
    top = Path(root.stdout.strip())
    listed = subprocess.run(
        ["git", "ls-files", "-z", "--cached", "--others", "--exclude-standard"],
        cwd=top,
        capture_output=True,
        check=True,
    )
    # A deleted file that is still in the index is not there to read.
    return top, [name.decode() for name in listed.stdout.split(b"\0") if name and (top / name.decode()).exists()]


def main() -> int:
    top, paths = tracked()
    problems = [(path, rule) for path in paths if (rule := misplaced(path))]
    integration(top, paths, problems)
    hacs(top, paths, problems)
    for path, rule in problems:
        print(f"{path}: {rule}", file=sys.stderr)
    return 1 if problems else 0


if __name__ == "__main__":
    sys.exit(main())
