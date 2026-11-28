# {{name}}

{{description}}

## Layout

- `app/` — the Android app ([0001](docs/adr/0001-repository-layout.md)): `MainActivity` and the Compose screen
  `TallyScreen`; the name under its icon is `app_name` in `app/src/main/res/values/strings.xml`.
- `domain/` — the app's logic (`Tally`) in plain Kotlin, with its JUnit tests.
- `gradle/libs.versions.toml` — every plugin and library version.
- `docs/adr/` — architecture decisions; `specs/` — requirements.
- `scripts/check-repo-structure.sh` — checks the layout, the domain module's imports, the catalog and the wrapper;
  `make check` runs it.

## Development

Needs JDK 17 or newer and the Android SDK with platform 37.1 (Android Studio installs both); point Gradle to the SDK with
`ANDROID_HOME` or `local.properties`, which stays out of Git. Set one of them only: with `ANDROID_SDK_ROOT` also set
to another folder the Android Gradle Plugin stops.

- `make check` — the layout check, Android lint, the unit tests and a debug build; run the same target in CI.
- `make build` — `app/build/outputs/apk/debug/app-debug.apk`, to install with `adb install`.
- `make test` — the unit tests only.

The app's ID and Kotlin package is `{{applicationId}}`; it runs on Android API {{minSdk}} and newer. The New project form
refuses an ID with a segment Kotlin cannot name a package by (`in`, `fun`, `val`, a leading digit…), and a two-part ID whose
second part is one letter (`a.b`; `a.bc` and `com.example.a` pass); `continue`,
`interface`, `package`, `typealias` and `typeof` it lets through, and the build stops on them.
