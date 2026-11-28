"""The dependency direction of docs/adr/0003-backend-dependency-direction.md, read from the imports of every module.

Top level: api -> apps, core; runtime -> apps, core; apps -> core; core -> nothing above it (core.app, the bootstrap,
mounts the root router). Inside a context: api -> application, contracts, infrastructure (wiring); application ->
domain, contracts; infrastructure -> domain, contracts; domain -> contracts; contracts -> nothing of the context.
A context imports another one only through its contracts.
"""

import ast
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
TOP = {"api": {"apps", "core"}, "runtime": {"apps", "core"}, "apps": {"core"}, "core": set()}
LAYERS = {
    "api": {"application", "contracts", "infrastructure"},
    "application": {"domain", "contracts"},
    "infrastructure": {"domain", "contracts"},
    "domain": {"contracts"},
    "contracts": set(),
}
BOOTSTRAP = {"core.app": {"api"}}


def imports(path: Path) -> set[str]:
    tree = ast.parse(path.read_text(encoding="utf-8"))
    found: set[str] = set()
    for node in ast.walk(tree):
        if isinstance(node, ast.Import):
            found.update(alias.name for alias in node.names)
        elif isinstance(node, ast.ImportFrom) and node.module and node.level == 0:
            found.add(node.module)
    return found


def broken(module: str, target: str) -> str | None:
    """Why importing target from module breaks the direction, or None."""
    source, aim = module.split("."), target.split(".")
    if aim[0] not in TOP or (aim[0] == source[0] and source[0] != "apps"):
        return None
    if aim[0] != source[0] and aim[0] not in TOP[source[0]] | BOOTSTRAP.get(module, set()):
        return f"{source[0]} may not import {aim[0]}"
    if source[0] == "apps" and aim[0] == "apps" and len(source) > 2 and len(aim) > 2:
        if source[1] != aim[1]:
            return (
                None if aim[2] == "contracts" else f"a context imports another only through its contracts, not {aim[2]}"
            )
        if source[2] != aim[2] and aim[2] not in LAYERS.get(source[2], set()):
            return f"{source[2]} may not import {aim[2]}"
    return None


def modules() -> list[tuple[str, Path]]:
    found = []
    for path in sorted(ROOT.rglob("*.py")):
        relative = path.relative_to(ROOT)
        if relative.parts[0] not in TOP:
            continue
        name = ".".join(relative.with_suffix("").parts).removesuffix(".__init__")
        found.append((name, path))
    return found


def test_every_import_follows_the_dependency_direction() -> None:
    problems = [
        f"{module} imports {target}: {reason}"
        for module, path in modules()
        for target in sorted(imports(path))
        if (reason := broken(module, target))
    ]
    assert problems == []


def test_the_check_refuses_what_the_direction_forbids() -> None:
    assert (
        broken("apps.system.domain.ports", "apps.system.infrastructure.version")
        == "domain may not import infrastructure"
    )
    assert (
        broken("apps.billing.application.services", "apps.system.domain.ports")
        == "a context imports another only through its contracts, not domain"
    )
    assert broken("core.settings", "apps.system.contracts.health") == "core may not import apps"
    assert broken("apps.system.api.router", "api.router") == "apps may not import api"
    assert broken("apps.billing.api.router", "apps.system.contracts.health") is None
    assert broken("core.app", "api.router") is None
