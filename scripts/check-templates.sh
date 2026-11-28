#!/bin/sh
# Renders every variant of every template with Makosh Git's scaffold CLI and runs `make check` in each project.
# usage: scripts/check-templates.sh <Makosh Git plugin folder> <work folder>
# TEMPLATES="<id> …" checks only those templates, SKIP="<id> …" leaves those out (a template that builds on macOS only).
# Exits with 1 when a template is refused or a variant fails; each variant's log stays in the work folder.
set -eu
plugin=$1
work=$2
repo=$(cd "$(dirname "$0")/.." && pwd)
cli="node --disable-warning=ExperimentalWarning $plugin/scripts/scaffold.ts"
mkdir -p "$work"
status=0
selected=0

# Checks, without the plugin, that a project got the repository's own common files: each file of common/files that
# takes no value, has no condition or new name in common/template.json, is not extended by the template (.gitignore,
# .editorconfig) and is not replaced by the template's own file must be in the project byte for byte.
common_files_match() {
  template=$1
  project=$2
  checked=0
  for source in $(cd "$repo/common/files" && find . -type f | sed 's|^\./||'); do
    case $source in .gitignore|.editorconfig) continue ;; esac
    grep -q '{{' "$repo/common/files/$source" && continue
    grep -q "\"$source\"" "$repo/common/template.json" && continue
    [ -e "$repo/templates/$template/files/$source" ] && continue
    if ! cmp -s "$repo/common/files/$source" "$project/$source"; then
      echo "common file $source is not the repository's in the project"
      return 1
    fi
    checked=$((checked + 1))
  done
  [ "$checked" -gt 0 ] || { echo "no common file to compare"; return 1; }
  echo "common files: $checked match common/files"
}
if $cli list "$repo" | grep '^refused'; then status=1; fi
for id in $($cli list "$repo" | grep -v '^refused' | cut -f1); do
  if [ -n "${TEMPLATES:-}" ]; then case " $TEMPLATES " in *" $id "*) ;; *) continue ;; esac; fi
  selected=$((selected + 1))
  case " ${SKIP:-} " in *" $id "*) echo "skip   $id"; continue ;; esac
  n=0
  $cli variants "$repo" "$id" | sort -u > "$work/$id.variants"
  while IFS= read -r values; do
    n=$((n + 1))
    out="$work/$id-$n"
    log="$work/$id-$n.log"
    if $cli render "$repo" "$id" --out "$out" --values "$values" --forge github > "$log" 2>&1 \
      && (cd "$out" && git init -q && git add -A \
        && { ! make -n bootstrap > /dev/null 2>&1 || make bootstrap; } \
        && { [ ! -f package.json ] || npm install --no-audit --no-fund; } \
        && git add -A && make check) >> "$log" 2>&1 \
      && common_files_match "$id" "$out" >> "$log" 2>&1; then
      echo "ok     $id-$n $values"
    else
      echo "FAILED $id-$n $values (see $log)"
      status=1
    fi
  done < "$work/$id.variants"
done
# A filter that names no template checks nothing: that is a failure, not a green run.
if [ -n "${TEMPLATES:-}" ] && [ "$selected" -eq 0 ]; then echo "TEMPLATES names no template: $TEMPLATES"; status=1; fi
exit "$status"
