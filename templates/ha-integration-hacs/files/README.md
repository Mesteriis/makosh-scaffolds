# {{title}}

{{description}}

A [Home Assistant](https://www.home-assistant.io/) integration installed through [HACS](https://hacs.xyz/).

## Layout

- `custom_components/{{domain}}/` — the integration ([0001](docs/adr/0001-repository-layout.md)): a config flow that
  asks for a label, one sensor whose state is `ready`, translations in English and Russian, and the brand icon.
- `tests/` — pytest-homeassistant tests against a real Home Assistant instance.
- `hacs.json` — what HACS shows; `homeassistant` is the oldest release the code runs on, 2026.9, the first whose
  schemas are probatio rather than voluptuous (the tests run on 2026.11.3).
- `docs/adr/` — architecture decisions; `specs/` — requirements.
- `scripts/check_repo_structure.py` — checks the layout, the manifest, `hacs.json` and the translations; `make check`
  runs it.

## Development

Needs [uv](https://docs.astral.sh/uv/); it installs Python 3.14, which Home Assistant 2026.11 needs.

- `make bootstrap` — creates the environment and `uv.lock`; commit it.
- `make check` — the layout check, Ruff, mypy and pytest; CI runs the same target.
- To try it in Home Assistant, copy `custom_components/{{domain}}/` into the `custom_components/` folder of its
  configuration and restart it, then add the integration under Settings → Devices & services.

## Publishing through HACS

Put the repository on GitHub as `{{repository}}`, give it a description and topics, and make a release whose tag is the
`version` in `manifest.json`. Users add it to HACS as a custom repository of the type Integration. Before submitting it
to the HACS default list, add HACS's own validation action and Home Assistant's hassfest to CI; they check what
`make check` does not, such as the values in the manifest.
