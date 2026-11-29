"""The dependency direction of docs/adr/0003-backend-dependency-direction.md, read from the imports of every module.

{{#http}}
Top level: api -> apps, core; runtime -> apps, core; apps -> core; core -> nothing above it (core.app, the bootstrap,
mounts the root router). Inside a context: api -> application, contracts, infrastructure (wiring); application ->
{{/http}}
{{^http}}
Top level: api -> apps, core; runtime -> apps, core; apps -> core; core -> nothing above it. Inside a context:
api -> application, contracts, infrastructure (wiring); application ->
{{/http}}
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
{{#http}}
BOOTSTRAP = {"core.app": {"api"}}
{{/http}}
{{^http}}
BOOTSTRAP: dict[str, set[str]] = {}
{{/http}}


def imports(path: Path, module: str) -> set[str]:
    """What a module imports, as absolute names: a relative import resolved from the module's package, and for
    `from X import Y` both X and X.Y (Y may be a module of package X, as `from apps.system import infrastructure`)."""
    tree = ast.parse(path.read_text(encoding="utf-8"))
    package = module.split(".") if path.name == "__init__.py" else module.split(".")[:-1]
    found: set[str] = set()
    for node in ast.walk(tree):
        if isinstance(node, ast.Import):
            found.update(alias.name for alias in node.names)
        elif isinstance(node, ast.ImportFrom):
            base = package[: len(package) - node.level + 1] if node.level else []
            target = ".".join([*base, *(node.module.split(".") if node.module else [])])
            if not target:
                continue
            found.add(target)
            found.update(target + "." + alias.name for alias in node.names if alias.name != "*")
    return found


{{#telemetry}}
TELEMETRY = {"structlog", "opentelemetry", "sentry_sdk", "prometheus_client", "prometheus_fastapi_instrumentator"}


{{/telemetry}}
def broken(module: str, target: str) -> str | None:
    """Why importing target from module breaks the direction, or None."""
    source, aim = module.split("."), target.split(".")
{{#db}}
    # The database's libraries belong to core.db, the contexts' infrastructure and migrations/ (docs/adr/0006).
{{/db}}
{{#probed}}
    infrastructure = source[0] == "apps" and source[2:3] == ["infrastructure"]
{{/probed}}
{{#db}}
    if aim[0] in {"sqlalchemy", "alembic", "asyncpg"} and source[:2] != ["core", "db"] and not infrastructure:
        where = source[2] if source[0] == "apps" and len(source) > 2 else source[0]
        return f"{where} may not import {aim[0]} (only core.db, infrastructure and migrations)"
{{/db}}
{{#jobs}}
    # The jobs' libraries belong to core.jobs, the contexts' infrastructure and runtime, which runs them (docs/adr/0007).
    jobs = source[:2] == ["core", "jobs"] or source[0] == "runtime"
    if aim[0] in {"taskiq", "taskiq_redis", "redis"} and not jobs and not infrastructure:
        where = source[2] if source[0] == "apps" and len(source) > 2 else source[0]
        return f"{where} may not import {aim[0]} (only core.jobs, infrastructure and runtime)"
{{/jobs}}
{{#telemetry}}
    # The telemetry's libraries belong to core.observability (docs/adr/0008); the rest logs through the standard library.
    if aim[0] in TELEMETRY and source[:2] != ["core", "observability"]:
        where = source[2] if source[0] == "apps" and len(source) > 2 else source[0]
        return f"{where} may not import {aim[0]} (only core.observability)"
{{/telemetry}}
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
        for target in sorted(imports(path, module))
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
{{#http}}
    assert broken("core.app", "api.router") is None
{{/http}}
{{^http}}
    assert broken("core.app", "api.router") == "core may not import api"
{{/http}}


def test_imports_are_read_as_absolute_names_whatever_their_form(tmp_path: Path) -> None:
    module = tmp_path / "bad.py"
    module.write_text(
        "from ..infrastructure.version import SettingsVersion\nfrom apps.system import infrastructure\nimport core.settings\n"
    )
    assert imports(module, "apps.system.domain.bad") == {
        "apps.system.infrastructure.version",
        "apps.system.infrastructure.version.SettingsVersion",
        "apps.system",
        "apps.system.infrastructure",
        "core.settings",
    }
    package = tmp_path / "__init__.py"
    package.write_text("from .ports import VersionSource\n")
    assert imports(package, "apps.system.domain") == {
        "apps.system.domain.ports",
        "apps.system.domain.ports.VersionSource",
    }
    assert broken("apps.system.domain.bad", "apps.system.infrastructure") == "domain may not import infrastructure"
{{#db}}


def test_the_database_libraries_stay_in_core_db_and_infrastructure() -> None:
    assert (
        broken("apps.notes.domain.ports", "sqlalchemy.orm")
        == "domain may not import sqlalchemy (only core.db, infrastructure and migrations)"
    )
    assert (
        broken("api.router", "sqlalchemy")
        == "api may not import sqlalchemy (only core.db, infrastructure and migrations)"
    )
    assert broken("runtime.cli", "sqlalchemy.orm") == (
        "runtime may not import sqlalchemy (only core.db, infrastructure and migrations)"
    )
    assert broken("apps.notes.application.services", "alembic") == (
        "application may not import alembic (only core.db, infrastructure and migrations)"
    )
    assert broken("runtime.bot.infrastructure", "asyncpg") == (
        "runtime may not import asyncpg (only core.db, infrastructure and migrations)"
    )
    assert broken("apps.notes.infrastructure.repository", "sqlalchemy") is None
    assert broken("core.db.session", "sqlalchemy.ext.asyncio") is None
{{/db}}
{{#jobs}}


def test_the_jobs_libraries_stay_in_core_jobs_infrastructure_and_runtime() -> None:
    assert (
        broken("apps.system.domain.ports", "taskiq")
        == "domain may not import taskiq (only core.jobs, infrastructure and runtime)"
    )
{{#http}}
    assert (
        broken("api.router", "taskiq_redis")
        == "api may not import taskiq_redis (only core.jobs, infrastructure and runtime)"
    )
{{/http}}
    assert broken("apps.system.application.services", "redis.asyncio") == (
        "application may not import redis (only core.jobs, infrastructure and runtime)"
    )
    assert (
        broken("core.settings", "taskiq") == "core may not import taskiq (only core.jobs, infrastructure and runtime)"
    )
    assert broken("apps.system.infrastructure.jobs", "taskiq.kicker") is None
    assert broken("core.jobs.broker", "taskiq_redis") is None
    assert broken("runtime.worker", "taskiq.receiver") is None
{{/jobs}}
{{#telemetry}}


def test_the_telemetry_libraries_stay_in_core_observability() -> None:
    assert (
        broken("apps.system.domain.ports", "structlog") == "domain may not import structlog (only core.observability)"
    )
    assert (
        broken("runtime.worker", "opentelemetry.trace")
        == "runtime may not import opentelemetry (only core.observability)"
    )
    assert broken("core.settings", "sentry_sdk") == "core may not import sentry_sdk (only core.observability)"
    assert broken("apps.system.infrastructure.database", "prometheus_client") == (
        "infrastructure may not import prometheus_client (only core.observability)"
    )
    assert broken("core.observability.logs", "structlog") is None
    assert broken("core.observability.tracing", "opentelemetry.sdk.trace") is None
    assert broken("runtime.worker", "logging") is None
{{/telemetry}}
