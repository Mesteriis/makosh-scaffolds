#!/bin/sh
# Checks the repository layout of docs/adr/0001-repository-layout.md over the files Git tracks or would add.
# Prints each misplaced path with the rule it breaks and exits with 1; exits with 0 when every path fits. Ignored
# files (.gitignore) are not looked at. POSIX sh and Git only: `make layout`, part of `make check`.
set -eu

root=$(git rev-parse --show-toplevel 2>/dev/null) || { echo "check-repo-structure: run it inside the project's Git repository" >&2; exit 2; }
cd "$root"

rule() {
  case $1 in
    */*) ;;
    .editorconfig|.env.example|.gitattributes|.gitignore|AGENTS.md|CHANGELOG.md|CLAUDE.md|CODE_OF_CONDUCT.md) return 0 ;;
    CONTRIBUTING.md|LICENSE|Makefile|README.md|README.ru.md|SECURITY.md|THIRD_PARTY_NOTICES.md) return 0 ;;
    .gitlab-ci.yml|azure-pipelines.yml) return 0 ;;
    *) echo "the root holds only the project's own files; code goes to src/service/"; return 0 ;;
  esac
  case $1 in
    src/service/go.mod|src/service/go.sum|src/service/Makefile|src/service/.golangci.yml) return 0 ;;
    src/service/cmd/*.go|src/service/internal/*.go) return 0 ;;
    src/service/cmd/*|src/service/internal/*) echo "src/service/cmd/ and internal/ hold Go code"; return 0 ;;
    src/service/*) echo "src/service/ holds go.mod, go.sum, Makefile, .golangci.yml, cmd/ and internal/"; return 0 ;;
{{#web}}
    src/frontend/package.json|src/frontend/package-lock.json|src/frontend/index.html|src/frontend/tsconfig.json) return 0 ;;
    src/frontend/vite.config.ts|src/frontend/eslint.config.js|src/frontend/src/*|src/frontend/public/*) return 0 ;;
    src/frontend/*) echo "src/frontend/ holds its package files, index.html, the configs, src/ and public/"; return 0 ;;
    src/*) echo "src/ holds the service in src/service/ and its web UI in src/frontend/"; return 0 ;;
{{/web}}
{{^web}}
    src/*) echo "src/ holds the service only, in src/service/"; return 0 ;;
{{/web}}
    *.go) echo "Go code lives in src/service/"; return 0 ;;
    docs/*|docker/*|scripts/*|specs/*|.github/*|.gitea/*) return 0 ;;
    *) echo "no folder ${1%%/*}/ in the layout"; return 0 ;;
  esac
}

git ls-files --cached --others --exclude-standard | {
  status=0
  while IFS= read -r path; do
    broken=$(rule "$path")
    if [ -n "$broken" ]; then
      echo "$path: $broken" >&2
      status=1
    fi
  done
  exit "$status"
}
