# Shared by build.sh and render.sh.
#   topic_dirs <topic|all>        -> topics/<topic> folders ("all" skips topics starting with _)
#   select_clips <topic_dir> [clip ...]  -> clip scripts (none / "all" = every clip;
#                                           "07" or "vacuum" = names starting with / containing it)
#   needs_build <topic_dir> <script> <blend>  -> true when the .blend is missing or stale
topic_dirs() {
  local want="${1:-}" d found=0
  if [[ -z "$want" ]]; then
    echo "Name a topic (or 'all'). Topics:" >&2
    for d in "$ROOT"/topics/*/; do echo "  $(basename "$d")" >&2; done
    return 1
  fi
  for d in "$ROOT"/topics/*/; do
    d="${d%/}"
    local n; n="$(basename "$d")"
    if [[ "$want" == all && "$n" != _* ]] || [[ "$n" == "$want" ]]; then echo "$d"; found=1; fi
  done
  if [[ $found -eq 0 ]]; then
    for d in "$ROOT"/topics/*/; do d="${d%/}"; [[ "$(basename "$d")" == "$want"* ]] && { echo "$d"; found=1; }; done
  fi
  [[ $found -eq 1 ]] || { echo "No topic matches '$want' (see topics/)" >&2; return 1; }
}

select_clips() {
  local tdir="$1"; shift
  local all=("$tdir"/clips/[0-9]*.py)
  [[ -e "${all[0]}" ]] || { echo "No clips in $tdir/clips" >&2; return 1; }
  if [[ $# -eq 0 || "$1" == "all" ]]; then printf '%s\n' "${all[@]}"; return; fi
  local found=0 a s n
  for a in "$@"; do
    for s in "${all[@]}"; do
      n="$(basename "$s" .py)"
      if [[ "$n" == "$a"* || "$n" == *"$a"* ]]; then printf '%s\n' "$s"; found=1; fi
    done
  done
  [[ $found -eq 1 ]] || { echo "No clip in $(basename "$tdir") matches: $*" >&2; return 1; }
}

needs_build() {
  local tdir="$1" script="$2" blend="$3" f
  [[ -f "$blend" ]] || return 0
  for f in "$script" "$tdir"/*.py "$tdir"/topic.json "$ROOT"/common/*.py "$ROOT"/common/sfx/sfx.json; do
    [[ -e "$f" && "$f" -nt "$blend" ]] && return 0
  done
  return 1
}
