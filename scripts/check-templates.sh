#!/bin/sh
# Renders every variant of every template with Makosh Git's scaffold CLI and runs `make check` in each project.
# usage: scripts/check-templates.sh <Makosh Git plugin folder> <work folder>
# TEMPLATES="<id> …" checks only those templates, SKIP="<id> …" leaves those out (a template that builds on macOS only).
# VARIANTS="<from>-<to>" (or "<from>-") checks only those of each template's variants, numbered as listed (sorted), so a
# long template can be checked in two jobs; a range that selects no variant of a template is a failure.
# INTEGRATION=1 also runs `make check-integration` where a project has it (it needs Docker).
# Exits with 1 when a template is refused or a variant fails; each variant's log stays in the work folder, and the last
# 60 lines of a failed variant's log are printed under its name, so a failure reads from the job's output.
set -eu
plugin=$1
work=$2
repo=$(cd "$(dirname "$0")/.." && pwd)
cli="node --disable-warning=ExperimentalWarning $plugin/scripts/scaffold.ts"
mkdir -p "$work"
status=0
from=1
to=0
if [ -n "${VARIANTS:-}" ]; then
  from=${VARIANTS%%-*}
  to=${VARIANTS#*-}
  case "$VARIANTS:$from:$to" in
    *-*:[0-9]*:*) case "$from$to" in *[!0-9]*) from="" ;; esac ;;
    *) from="" ;;
  esac
  [ -n "$from" ] && [ "$from" -ge 1 ] || { echo "VARIANTS is <from>-<to> or <from>-, from 1: $VARIANTS"; exit 1; }
  [ -n "$to" ] || to=0
fi
selected=0

# Checks, without the plugin, that a project got the repository's own common files: each file of common/files that
# takes no value, has no condition or new name in common/template.json, is not extended by the template (.gitignore,
# .editorconfig) and is not replaced by the template's own file or a file of a module it takes must be in the project
# byte for byte. The modules are read from the template's one-line "modules" array.
common_files_match() {
  template=$1
  project=$2
  checked=0
  modules=$(grep -o '"modules": *\[[^]]*\]' "$repo/templates/$template/template.json" | grep -o '"id": *"[^"]*"' | sed 's/.*"\([^"]*\)"$/\1/' || true)
  for source in $(cd "$repo/common/files" && find . -type f | sed 's|^\./||'); do
    case $source in .gitignore|.editorconfig) continue ;; esac
    grep -q '{{' "$repo/common/files/$source" && continue
    grep -q "\"$source\"" "$repo/common/template.json" && continue
    [ -e "$repo/templates/$template/files/$source" ] && continue
    taken=no
    for module in $modules; do [ -e "$repo/modules/$module/files/$source" ] && taken=yes; done
    [ $taken = yes ] && continue
    if ! cmp -s "$repo/common/files/$source" "$project/$source"; then
      echo "common file $source is not the repository's in the project"
      return 1
    fi
    checked=$((checked + 1))
  done
  [ "$checked" -gt 0 ] || { echo "no common file to compare"; return 1; }
  echo "common files: $checked match common/files"
}
# A template's own copy of a module's file (the module listed with "except" in its template.json) must be the module's
# file once the copy's sections of its own flag are taken out: {{#flag}} blocks dropped, {{^flag}} blocks kept. So the
# two cannot drift apart unseen. Each line: copy, module's file, flag.
COPIES="templates/fullstack-uv-vue/files/src/frontend/package.json modules/frontend-vue-fsd/files/src/frontend/package.json contract"
copies_match() {
  echo "$COPIES" | while read -r copy module flag; do
    [ -n "$copy" ] || continue
    awk -v f="$flag" '
      $0 == "{{#" f "}}" { open[++n] = "#"; next }
      $0 == "{{^" f "}}" { open[++n] = "^"; next }
      $0 == "{{/" f "}}" { n--; next }
      { hidden = 0; for (i = 1; i <= n; i++) if (open[i] == "#") hidden = 1; if (!hidden) print }
    ' "$repo/$copy" > "$work/copy-without-$flag"
    if ! cmp -s "$work/copy-without-$flag" "$repo/$module"; then
      said=$(cmp "$work/copy-without-$flag" "$repo/$module" 2>&1 || true)
      line=$(echo "$said" | sed -n 's/.* line \([0-9]*\).*/\1/p')
      # One file ends first ("EOF on …"): the first line the other has more is the one after.
      case $said in *EOF*) line=$((${line:-$(wc -l < "$work/copy-without-$flag")} + 1)) ;; esac
      [ -n "$line" ] || line=1
      echo "$copy without its $flag sections is not $module: line $line is"
      echo "  in the copy:  $(sed -n "${line}p" "$work/copy-without-$flag")"
      echo "  in the module: $(sed -n "${line}p" "$repo/$module")"
      exit 1
    fi
    echo "$copy is $module but for its $flag sections"
  done
}
# Every file a template lists under a module's "except" must be in COPIES: a copy without its check would drift unseen.
for manifest in "$repo"/templates/*/template.json; do
  template=$(basename "$(dirname "$manifest")")
  for path in $(grep -o '"except": *\[[^]]*\]' "$manifest" | grep -o '"[^"]*"' | grep -v '"except"' | tr -d '"'); do
    case " $(echo "$COPIES" | cut -d' ' -f1 | tr '\n' ' ') " in
      *" templates/$template/files/$path "*) ;;
      *) echo "templates/$template lists $path under a module's except, but COPIES has no line for its copy"; status=1 ;;
    esac
  done
done
if ! copies_match; then status=1; fi
# The CLI lists the templates offered on stdout and each refused one on stderr, and exits 1 when any is refused.
if ! $cli list "$repo" > "$work/list.txt"; then echo "the CLI refused a template or failed (above)"; status=1; fi
for id in $(cut -f1 "$work/list.txt"); do
  if [ -n "${TEMPLATES:-}" ]; then case " $TEMPLATES " in *" $id "*) ;; *) continue ;; esac; fi
  selected=$((selected + 1))
  case " ${SKIP:-} " in *" $id "*) echo "skip   $id"; continue ;; esac
  n=0
  checked=0
  $cli variants "$repo" "$id" | sort -u > "$work/$id.variants"
  while IFS= read -r values; do
    n=$((n + 1))
    if [ "$n" -lt "$from" ] || { [ "$to" -gt 0 ] && [ "$n" -gt "$to" ]; }; then continue; fi
    checked=$((checked + 1))
    out="$work/$id-$n"
    log="$work/$id-$n.log"
    if $cli render "$repo" "$id" --out "$out" --values "$values" --forge github > "$log" 2>&1 \
      && (cd "$out" && git init -q && git add -A \
        && { ! make -n bootstrap > /dev/null 2>&1 || make bootstrap; } \
        && { [ ! -f package.json ] || npm install --no-audit --no-fund; } \
        && git add -A && make check \
        && { [ "${INTEGRATION:-}" != 1 ] || ! make -n check-integration > /dev/null 2>&1 || make check-integration; }) >> "$log" 2>&1 \
      && common_files_match "$id" "$out" >> "$log" 2>&1; then
      echo "ok     $id-$n $values"
    else
      echo "FAILED $id-$n $values (see $log)"
      echo "--- $id-$n: the last 60 lines of its log"
      tail -n 60 "$log"
      echo "--- end of $id-$n"
      status=1
    fi
  done < "$work/$id.variants"
  if [ -n "${VARIANTS:-}" ] && [ "$checked" -eq 0 ]; then echo "VARIANTS selects no variant of $id: $VARIANTS of $n"; status=1; fi
done
# A filter that names no template checks nothing: that is a failure, not a green run.
if [ -n "${TEMPLATES:-}" ] && [ "$selected" -eq 0 ]; then echo "TEMPLATES names no template: $TEMPLATES"; status=1; fi
exit "$status"
