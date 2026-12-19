#!/usr/bin/env bash
# Start a new topic (one blog post / video) from templates/topic.
#   ./new_topic.sh <name> "<title>" [article-url] [kicker]
#   ./new_topic.sh redis-persistence "How Redis persists data" https://www.jayeshkarli.dev/blog/redis-persistence
# name: lowercase-with-dashes; it becomes topics/<name>, build/<name>, render/<name>.
set -euo pipefail
ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
NAME="${1:-}"; TITLE="${2:-}"; ARTICLE="${3:-}"; KICKER="${4:-${NAME//-/ }}"
if [[ ! "$NAME" =~ ^[a-z0-9][a-z0-9-]*$ || -z "$TITLE" ]]; then sed -n '2,5p' "$0" | sed 's/^# \{0,1\}//' >&2; exit 1; fi
DEST="$ROOT/topics/$NAME"
[[ -e "$DEST" ]] && { echo "topics/$NAME already exists" >&2; exit 1; }
cp -R "$ROOT/templates/topic" "$DEST"
python3 - "$DEST" "$NAME" "$TITLE" "$ARTICLE" "$KICKER" <<'PY'
import json, sys
dest, name, title, article, kicker = sys.argv[1:]
vals = {"__NAME__": name, "__TITLE__": title, "__ARTICLE__": article, "__KICKER__": kicker}
for f, enc in (("topic.json", lambda v: json.dumps(v)[1:-1]), ("README.md", lambda v: v)):
    p = dest + "/" + f
    s = open(p).read()
    for k, v in vals.items():
        s = s.replace(k, enc(v))
    open(p, "w").write(s)
json.load(open(dest + "/topic.json"))
PY
echo "Created topics/$NAME. Next: read AGENTS.md, then ./build.sh $NAME && ./render.sh stills $NAME"
