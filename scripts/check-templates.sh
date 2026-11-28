#!/bin/sh
# Renders every variant of every template with Makosh Git's scaffold CLI and runs `make check` in each project.
# usage: scripts/check-templates.sh <Makosh Git plugin folder> <work folder>
# Exits with 1 when a template is refused or a variant fails; each variant's log stays in the work folder.
set -eu
plugin=$1
work=$2
repo=$(cd "$(dirname "$0")/.." && pwd)
cli="node --disable-warning=ExperimentalWarning $plugin/scripts/scaffold.ts"
mkdir -p "$work"
status=0
if $cli list "$repo" | grep '^refused'; then status=1; fi
for id in $($cli list "$repo" | grep -v '^refused' | cut -f1); do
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
        && git add -A && make check) >> "$log" 2>&1; then
      echo "ok     $id-$n $values"
    else
      echo "FAILED $id-$n $values (see $log)"
      status=1
    fi
  done < "$work/$id.variants"
done
exit "$status"
