#!/bin/sh
# Checks the layout of docs/adr/0001-repository-layout.md over the files Git tracks or would add: where files live,
# that the domain module imports no Android, that versions live in the version catalog and that the wrapper checks the
# Gradle it downloads. Prints each problem with the rule it breaks and exits with 1; exits with 0 when everything fits.
# Ignored files (.gitignore) are not looked at. POSIX sh and Git only: `make layout`, part of `make check`.
set -u
root=$(git rev-parse --show-toplevel 2>/dev/null) || { echo "check-repo-structure: run it inside the project's Git repository" >&2; exit 2; }
cd "$root" || exit 2
problems=$(mktemp) || { echo "check-repo-structure: cannot make a temporary file" >&2; exit 2; }
trap 'rm -f "$problems"' EXIT
say() { printf '%s: %s\n' "$1" "$2" >> "$problems"; }

git ls-files -z --cached --others --exclude-standard | tr '\0' '\n' | while IFS= read -r path; do
  [ -e "$path" ] || continue
  case $path in
    */*) ;;
    .editorconfig|.gitattributes|.gitignore|AGENTS.md|CHANGELOG.md|CLAUDE.md|CODE_OF_CONDUCT.md|CONTRIBUTING.md|LICENSE|\
    Makefile|README.md|README.ru.md|SECURITY.md|THIRD_PARTY_NOTICES.md|build.gradle.kts|settings.gradle.kts|\
    gradle.properties|gradlew|gradlew.bat|keystore.properties.example|.gitlab-ci.yml|azure-pipelines.yml) continue ;;
    *) say "$path" "the root holds only the project's own files; code goes to app/ or domain/"; continue ;;
  esac
  case $path in
    app/*|domain/*|docs/*|scripts/*|specs/*|.github/*|.gitea/*) ;;
    gradle/libs.versions.toml|gradle/wrapper/gradle-wrapper.jar|gradle/wrapper/gradle-wrapper.properties) ;;
    # Written by ./gradlew updateDaemonJvm and by Android Studio's Daemon JVM criteria.
    gradle/gradle-daemon-jvm.properties) ;;
    gradle/*) say "$path" "gradle/ holds libs.versions.toml, the wrapper and the daemon JVM criteria only" ;;
    *) say "$path" "no folder ${path%%/*}/ in the layout" ;;
  esac
  case $path in
    app/*|domain/*) ;;
    *.kt|*.java) say "$path" "code lives in app/ or domain/" ;;
  esac
  case $path in
    domain/*.kt|domain/*.java)
      grep -nE '^[[:space:]]*import[[:space:]]+(android|androidx)\.' "$path" | while IFS= read -r line; do
        say "$path" "the domain module imports no Android (${line#*import }); screens and Android code go to app/"
      done ;;
  esac
  case $path in
    settings.gradle.kts) ;;
    *.gradle.kts)
      # "group:artifact:<anything>", `version "…"` or `version = "…"` in a build file, outside a // comment: the version
      # belongs in the catalog. (settings.gradle.kts may name a settings plugin's version: the catalog does not reach it.)
      grep -nE '"[A-Za-z0-9_.-]+:[A-Za-z0-9_.-]+:[^"]+"|\)[[:space:]]+version[[:space:]]+"|version[[:space:]]*=[[:space:]]*"' "$path" | grep -vE '^[0-9]+:[[:space:]]*//' | while IFS= read -r line; do
        say "$path" "line ${line%%:*} names a version; versions live in gradle/libs.versions.toml"
      done ;;
  esac
done

wrapper=gradle/wrapper/gradle-wrapper.properties
if [ ! -f "$wrapper" ]; then
  say "$wrapper" "missing: the Gradle wrapper says which Gradle builds the project"
elif ! grep -qE '^distributionSha256Sum=[0-9a-f]{64}$' "$wrapper"; then
  say "$wrapper" "distributionSha256Sum is required: the wrapper checks the Gradle it downloads"
fi

if [ -s "$problems" ]; then cat "$problems" >&2; exit 1; fi
exit 0
