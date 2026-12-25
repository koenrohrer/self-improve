# ship.sh "message": ship main as it stands, only if its commit is the one GitHub has checked
set -euo pipefail
S="$(cd "$(dirname "$0")" && pwd)"; G() { git -c core.fsmonitor=false -c core.hooksPath=/dev/null "$@"; }
[ "$(G branch --show-current)" = main ]; [ -z "$(G status --short)" ]; C=$(G rev-parse HEAD); [ "$C" = "$2" ]
G fetch -q origin; G merge-base --is-ancestor origin/main HEAD
for k in $(seq 1 60); do R=$(gh run list -R koenrohrer/self-improve --commit "$C" --limit 20 --json databaseId,headSha,conclusion -q ".[]|select(.headSha==\"$C\" and .conclusion==\"success\")|.databaseId" | head -1) || true; [ -z "$R" ] || break; sleep 60; done; [ -n "$R" ]; echo "checked by run $R"
PYTHONPATH=$S/shim python3 -B dev/release.py ship "$1" 2>&1 | cut -c1-260
G fetch -q origin; echo "released commit $(G rev-parse --short origin/main), checked commit ${C:0:7}"; [ "$(G rev-parse origin/main)" = "$C" ]
