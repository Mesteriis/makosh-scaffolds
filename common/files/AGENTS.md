# Instructions for coding agents

{{description}}

## Commands

- `make check` — formatting, linting, type checks and tests. Run it after every change; CI runs the same target.
- `make test` — tests only.

## Rules

- Keep the repository layout of [docs/adr/0001-repository-layout.md](docs/adr/0001-repository-layout.md): `make check`
  fails on a file outside it. Change the layout with a new decision record, then the check, in the same change.
- Make the smallest change that solves the task, in the style of the surrounding code, with a test for new behaviour.
- Keep secrets out of the repository: configuration comes from the environment, `.env.example` lists the keys.
- Record third-party code or assets in `THIRD_PARTY_NOTICES.md` in the same change.
- Update `CHANGELOG.md` under Unreleased for user-visible changes.
