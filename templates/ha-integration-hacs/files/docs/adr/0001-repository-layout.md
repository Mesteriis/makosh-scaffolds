# 0001. Repository layout for HACS

- Status: Accepted
- Date: {{year}}
- Deciders: the project's maintainers
- Supersedes: —
- Superseded by: —

## Context

The project is one Home Assistant integration, installed through HACS. HACS takes the integration from
`custom_components/<domain>/` at the repository's root and reads `hacs.json` there; Home Assistant reads the
integration's `manifest.json`, its translations and, from 2026.3, its brand icon. A mistake in these files shows only
after the integration is installed, so it should be caught before.

## Decision

- `custom_components/{{domain}}/` holds the integration and nothing else is in `custom_components/`: `__init__.py`,
  `manifest.json`, `config_flow.py`, the platforms (`sensor.py`), `const.py`, `translations/` and `brand/icon.png`.
- The root holds the files about the repository (README, licence, changelog, agent instructions, editor and Git
  settings, pre-commit, CI), `hacs.json`, `pyproject.toml` with `uv.lock` for the tools and tests, and the `Makefile`.
- `tests/` holds the tests, run by pytest-homeassistant against a real Home Assistant instance; `docs/adr/` keeps the
  decisions, `specs/` the requirements, `scripts/` the repository's own scripts.
- `scripts/check_repo_structure.py`, run by `make check`, checks over the files Git tracks or would add:
  - the layout above, and that `.py` files are only in `custom_components/`, `tests/` and `scripts/`;
  - one integration in `custom_components/`, with `__init__.py`, `manifest.json`, `brand/icon.png` and
    `translations/en.json`;
  - that `manifest.json` has `domain`, `name`, `codeowners`, `documentation`, `issue_tracker` and `version`, and its
    `domain` is its folder's name;
  - that `hacs.json` has a `name` and no key HACS does not know;
  - that every file in `translations/` has the same keys as `en.json`.

## Consequences

- An integration that HACS would not list, or a translation that lost a key, fails CI rather than a user's install.
- The checks read the files, they do not run HACS or hassfest: the values themselves (an `iot_class` Home Assistant
  knows, a valid version) are left to them, as the README says.
- Tests pin one Home Assistant release through pytest-homeassistant; moving to the next one is a change of that pin.
- `hacs.json` names 2026.9 as the oldest release: the config flow's schema is probatio, which Home Assistant uses
  instead of voluptuous from 2026.9; HACS does not offer the integration to an older one.

## Alternatives considered

- The HACS action and hassfest in CI. They check more, but run third-party actions on every push and need the
  repository on GitHub; they are the next step the README names, not part of the template.
- The integration in `src/`. HACS reads only `custom_components/` at the root, so the integration would have to be
  copied there for each release.
