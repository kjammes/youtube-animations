#!/usr/bin/env bash
# Build clip scenes (.blend) from topics/<topic>/clips/*.py.
#   ./build.sh postgres-heap           every clip of a topic
#   ./build.sh postgres-heap 07 10     clips whose names start with / contain 07, 10
#   ./build.sh all                     every topic (topics starting with _ are skipped)
#   ./build.sh postgres-heap --no-sfx  build without sound strips
# Output: build/<topic>/<clip>.blend (+ <clip>.build.log)
set -uo pipefail
ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
BLENDER="${BLENDER:-/Applications/Blender.app/Contents/MacOS/Blender}"
source "$ROOT/common/lib.sh"

SFX=1; ARGS=()
for a in "$@"; do case "$a" in --no-sfx) SFX=0 ;; -*) echo "Unknown option: $a" >&2; exit 1 ;; *) ARGS+=("$a") ;; esac; done
TOPICS=$(topic_dirs "${ARGS[0]:-}") || exit 1
fail=0
for tdir in $TOPICS; do
  topic="$(basename "$tdir")"
  mkdir -p "$ROOT/build/$topic"
  CLIPS=$(select_clips "$tdir" ${ARGS[@]:1}) || { fail=1; continue; }
  for script in $CLIPS; do
    name="$(basename "$script" .py)"
    out="$ROOT/build/$topic/$name.blend"
    log="$ROOT/build/$topic/$name.build.log"
    if "$BLENDER" -b --factory-startup --python-exit-code 1 --python "$ROOT/common/run_clip.py" -- \
         --clip "$script" --out "$out" --sfx $SFX >"$log" 2>&1 && grep -q '^Saved: ' "$log"; then
      sed -n '/^Clip: /,/^Saved: /p' "$log" | sed -n 2p | sed "s|^ *|  $topic/$name  |"
    else
      echo "  $topic/$name  FAILED (see build/$topic/$name.build.log)" >&2
      grep -E "Error|Traceback|line [0-9]+" "$log" | grep -v DeprecationWarning | tail -8 >&2
      fail=1
    fi
  done
done
exit $fail
