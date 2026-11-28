# {{title}}

{{description}}

## Layout

- `Package.swift` — three targets in `src/` ([0001](docs/adr/0001-repository-layout.md)):
  - `src/{{module}}Core/` — the app's logic (`Tally`), free of any UI framework;
  - `src/{{module}}UI/` — the SwiftUI views and the state they watch;
  - `src/{{module}}/` — the executable that opens the window.
- `tests/{{module}}CoreTests/` — Swift Testing tests of the logic.
- `docs/adr/` — architecture decisions; `specs/` — requirements.
- `scripts/check-repo-structure.swift` — checks the layout and that Core imports no UI; `make check` runs it.

## Development

Needs macOS 14 or newer and Xcode, or the Swift toolchain, with Swift 6.

- `make run` — builds the app and opens its window.
- `make check` — the layout check, `swift format lint`, `swift build` and `swift test`; run the same target in CI.
- `make fmt` — formats the sources with `swift format`.

CI needs a macOS runner, as SwiftUI builds only there. On GitHub, minutes on macOS runners are free for public
repositories and are billed at a higher rate than Linux ones for private repositories.
