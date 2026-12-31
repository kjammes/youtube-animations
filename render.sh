#!/usr/bin/env bash
# Render clips.
#
#   ./render.sh preview <topic> [clip ...]          960x540 draft     -> render/<topic>/preview/<clip>.mp4
#   ./render.sh 4k      <topic> [clip ...]          3840x2160 final   -> render/<topic>/<clip>_4k.mp4 (+ <clip>_sfx.wav)
#   ./render.sh 4k      <topic> [clip ...] --alpha  transparent bg    -> render/<topic>/<clip>_4k_alpha.mov (ProRes 4444)
#   ./render.sh stills  <topic> [clip ...]          6 PNGs per clip   -> render/<topic>/stills/
#   --no-sfx   silent video (the sound strips are muted for this render)
#
# <topic> is a folder in topics/ (or "all"); clips are picked like build.sh.
# - A clip whose .blend is missing or older than its script, the topic's
#   modules, topic.json, common/*.py or common/sfx/sfx.json is rebuilt first.
# - Each video renders into a temp file and only replaces the previous one once
#   every frame is there and the container checks out; Ctrl+C leaves the
#   previous file untouched.
# - Full Blender output of the last render: render/render.log. To run several renders at
#   once, give each its own log: HK_LOG_TAG=a ./render.sh ... -> render/render.a.log
set -uo pipefail
ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
BLENDER="${BLENDER:-/Applications/Blender.app/Contents/MacOS/Blender}"
source "$ROOT/common/lib.sh"

MODE="${1:-}"; [[ $# -gt 0 ]] && shift
ALPHA=0; SFX=1; ARGS=()
for a in "$@"; do
  case "$a" in
    --alpha) ALPHA=1 ;;
    --no-sfx) SFX=0 ;;
    -*) echo "Unknown option: $a" >&2; exit 1 ;;
    *) ARGS+=("$a") ;;
  esac
done
case "$MODE" in
  preview|4k|stills) ;;
  *) sed -n '3,9p' "$0" | sed 's/^# \{0,1\}//' >&2; exit 1 ;;
esac
if [[ $ALPHA -eq 1 && "$MODE" != 4k ]]; then echo "--alpha goes with 4k" >&2; exit 1; fi
if [[ ! -x "$BLENDER" ]]; then echo "Blender not found at $BLENDER (set BLENDER=/path/to/blender)" >&2; exit 1; fi
TOPICS=$(topic_dirs "${ARGS[0]:-}") || exit 1

mkdir -p "$ROOT/render"
LOG="$ROOT/render/render${HK_LOG_TAG:+.$HK_LOG_TAG}.log"
TMP=""
trap '[[ -n "$TMP" ]] && rm -f "$TMP"; echo; echo "Interrupted: previous files left untouched."; exit 130' INT TERM

failed=0
for tdir in $TOPICS; do
  topic="$(basename "$tdir")"
  OUTDIR="$ROOT/render/$topic"
  mkdir -p "$OUTDIR/preview" "$OUTDIR/stills" "$ROOT/build/$topic"
  CLIPS=$(select_clips "$tdir" ${ARGS[@]:1}) || { failed=1; continue; }
  for script in $CLIPS; do
    name="$(basename "$script" .py)"
    blend="$ROOT/build/$topic/$name.blend"
    label="$topic/$name"
    if needs_build "$tdir" "$script" "$blend"; then
      "$ROOT/build.sh" "$topic" "$name" >/dev/null || { echo "  $label: build failed (./build.sh $topic $name)" >&2; failed=1; continue; }
    fi

    if [[ "$MODE" == stills ]]; then
      "$BLENDER" -b "$blend" --python "$ROOT/common/stills.py" -- --out "$OUTDIR/stills" --n 6 --pct 50 >"$LOG" 2>&1
      echo "  $label: $(grep -c '^STILL ' "$LOG") stills in render/$topic/stills/"
      continue
    fi

    WAV=""
    case "$MODE$ALPHA" in
      preview0) out="$OUTDIR/preview/$name.mp4"; ext=mp4 ;;
      4k0)      out="$OUTDIR/${name}_4k.mp4";    ext=mp4; [[ $SFX -eq 1 ]] && WAV="$OUTDIR/${name}_sfx.wav" ;;
      4k1)      out="$OUTDIR/${name}_4k_alpha.mov"; ext=mov ;;
    esac
    TMP="$OUTDIR/.rendering.$$.$ext"
    t0=$(date +%s)
    HK_OUT="$TMP" HK_MODE="$MODE" HK_ALPHA="$ALPHA" HK_SFX="$SFX" HK_WAV="$WAV" \
      "$BLENDER" -b "$blend" --python "$ROOT/common/render_settings.py" -a >"$LOG" 2>&1 &
    pid=$!
    want=""
    while kill -0 $pid 2>/dev/null; do
      [[ -z "$want" ]] && want="$(grep -m1 -o 'HK_FRAMES=[0-9]*' "$LOG" | cut -d= -f2)"
      n=$(grep -cE 'Append frame|Video append frame' "$LOG" 2>/dev/null)
      printf '\r  %-36s frame %s / %s ' "$label" "${n:-0}" "${want:-?}"
      sleep 1
    done
    wait $pid; status=$?
    [[ -z "$want" ]] && want="$(grep -m1 -o 'HK_FRAMES=[0-9]*' "$LOG" | cut -d= -f2)"
    n=$(grep -cE 'Append frame|Video append frame' "$LOG" 2>/dev/null)
    ok=1
    [[ $status -eq 0 && -s "$TMP" && "$n" == "$want" ]] || ok=0
    # An MP4/MOV is only complete once it has its 'moov' index atom.
    [[ $ok -eq 1 ]] && { LC_ALL=C grep -q 'moov' "$TMP" || ok=0; }
    if [[ $ok -eq 1 ]]; then
      mv -f "$TMP" "$out"; TMP=""
      extra=""; [[ -n "$WAV" && -s "$WAV" ]] && extra=" + ${WAV#$ROOT/}"
      printf '\r  %-36s done: %s (%s, %s frames, %ss)%s\n' "$label" "${out#$ROOT/}" "$(du -h "$out" | cut -f1 | tr -d ' ')" "$n" "$(( $(date +%s) - t0 ))" "$extra"
    else
      rm -f "$TMP"; TMP=""
      printf '\r  %-36s FAILED (exit %s, %s / %s frames); see ${LOG#$ROOT/}\n' "$label" "$status" "${n:-0}" "${want:-?}" >&2
      failed=1
    fi
  done
done
exit $failed
