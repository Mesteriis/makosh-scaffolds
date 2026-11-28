# 0001. Repository layout and modules

- Status: Accepted
- Date: {{year}}
- Deciders: the project's maintainers
- Supersedes: —
- Superseded by: —

## Context

The project is one Android app. Its logic should be tested on the JVM, without a device, and should not depend on the
Android classes the screens use. The build should be the same on every machine and in CI.

## Decision

- Two Gradle modules at the root, included by `settings.gradle.kts`:
  - `domain/` — the app's logic in plain Kotlin (the Kotlin JVM plugin, no Android); it imports nothing from
    `android.` or `androidx.`, and its tests run on the JVM;
  - `app/` — the Android app: its activity and Jetpack Compose screens, using `domain`.
- `gradle/libs.versions.toml` holds every plugin and library version; build files refer to it and name no versions.
- The Gradle wrapper (`gradlew`, `gradle/wrapper/`) fixes the Gradle version, and its `distributionSha256Sum` makes it
  check the Gradle it downloads.
- The root holds the files about the repository (README, licence, changelog, agent instructions, editor and Git
  settings, CI), the Gradle build files and the `Makefile`; `docs/adr/` keeps the decisions, `specs/` the requirements,
  `scripts/` the repository's own scripts.
- `make check` runs:
  - `scripts/check-repo-structure.sh` over the files Git tracks or would add: the layout above, that `.kt` files are
    only in `app/` and `domain/`, that `domain/` imports no Android, that no build file names a version and that the
    wrapper has its `distributionSha256Sum`;
  - `./gradlew check assembleDebug`: Android lint, the unit tests of both modules and a debug build.

## Consequences

- The logic is tested in seconds on the JVM; what the screens show is left to review and to running the app.
  Instrumented tests on a device or emulator are a later decision (`connectedAndroidTest`).
- The app compiles against API 37.1, the oldest the catalog's Compose libraries accept, and targets API 36, what Google Play asks of new apps and updates; a newer target is
  a change of `targetSdk` with its behaviour changes read first.
- A release build is not signed: signing keys stay outside the repository and are added with the project's release.

## Alternatives considered

- One module. Simpler, but nothing would stop the logic from using Android classes, and its tests would need
  Robolectric or a device.
- Versions in each build file. They drift apart between modules; the catalog keeps one of each.
