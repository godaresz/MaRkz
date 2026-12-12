#!/usr/bin/env bash
# Push the freshly built dashboard to GitHub so GitHub Pages redeploys it.
# Usage: GH_TOKEN=<fine-grained PAT, Contents: read/write on godaresz/MaRkz only> push_dash.sh [path/to/index.html]
# Run it at the end of each snapshot task, right after mk_dash.py has written dash/index.html.
set -euo pipefail
: "${GH_TOKEN:?set GH_TOKEN}"
REPO="${REPO:-godaresz/MaRkz}"
SRC="${1:-/home/claude/out/data/dash/index.html}"
API="https://api.github.com/repos/$REPO/contents/dash/index.html"
H=(-H "Authorization: Bearer $GH_TOKEN" -H "Accept: application/vnd.github+json")
[ -s "$SRC" ] || { echo "missing $SRC" >&2; exit 1; }

# blob sha of the file already on main (empty if absent)
SHA=$(curl -fsS "${H[@]}" "$API?ref=main" | python3 -c 'import sys,json;print(json.load(sys.stdin).get("sha",""))' || true)
LOCAL=$(python3 - "$SRC" <<'PY'
import hashlib,sys
b=open(sys.argv[1],'rb').read()
print(hashlib.sha1(b'blob %d\0'%len(b)+b).hexdigest())
PY
)
[ "$SHA" = "$LOCAL" ] && { echo "dash unchanged, nothing to push"; exit 0; }

BODY=$(mktemp); trap 'rm -f "$BODY"' EXIT
python3 - "$SRC" "$SHA" > "$BODY" <<'PY'
import base64,json,sys,datetime
c=base64.b64encode(open(sys.argv[1],'rb').read()).decode()
d={"message":"Update seat dashboard "+datetime.datetime.utcnow().strftime("%Y-%m-%d %H:%M UTC"),"content":c,"branch":"main"}
if sys.argv[2]: d["sha"]=sys.argv[2]
print(json.dumps(d))
PY
curl -fsS -X PUT "${H[@]}" "$API" -d @"$BODY" -o /dev/null
echo "pushed dash/index.html to $REPO"
