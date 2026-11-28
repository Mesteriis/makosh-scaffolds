# 0001. Repository layout and layers

- Status: Accepted
- Date: {{year}}
- Deciders: the project's maintainers
- Supersedes: —
- Superseded by: —

## Context

The project is one macOS app in Swift. Its logic should be tested without a window, and the code that draws the window
should not grow into the logic. Swift Package Manager builds and tests it from the command line, the same on a
developer's Mac and in CI, without an Xcode project to keep in step.

## Decision

- `Package.swift` at the root describes three targets in `src/`, each in its folder:
  - `{{module}}Core` — the app's logic; it imports no UI framework (SwiftUI, AppKit, UIKit, Cocoa, Combine) and no UI
    target;
  - `{{module}}UI` — the SwiftUI views and the observable state they watch; it uses Core;
  - `{{module}}` — the executable that starts the app with a window; it uses UI only.
  A target may import only the targets `Package.swift` lists as its dependencies, so the compiler keeps the direction
  App → UI → Core.
- `tests/` holds the test targets, each named `<Target>Tests` (the layout check holds the name), written with Swift
  Testing.
- The root holds the files about the repository (README, licence, changelog, agent instructions, editor and Git
  settings, CI), `Package.swift`, `.swift-format` and the `Makefile`; `docs/adr/` keeps the decisions, `specs/` the
  requirements, `scripts/` the repository's own scripts.
- `make check` runs:
  - `scripts/check-repo-structure.swift` over the files Git tracks or would add: the layout above, that `.swift` files
    are only in `src/`, `tests/` and `scripts/` (and `Package.swift`), and that no file of a `…Core` target imports a UI
    framework or a `…UI` target;
  - `swift format lint --strict`, `swift build` and `swift test`.

## Consequences

- The logic is tested in `swift test` without starting the app; what the views show is left to review and to running
  the app.
- `swift run {{module}}` opens the window, but makes no `.app` bundle: signing, an icon and a bundle are a later
  decision, with an Xcode project or a packaging script.
- CI needs a macOS runner, as SwiftUI and AppKit exist only on macOS.

## Alternatives considered

- An Xcode project. It gives bundles and signing from the start, but its project file is hard to review and to merge,
  and `xcodebuild` is slower to run in CI than `swift build`.
- One target. Simpler, but nothing would stop the logic from importing SwiftUI.
