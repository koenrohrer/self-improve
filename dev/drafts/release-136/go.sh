# Makes the commit of 0.2.136 on a clean, up to date main that holds the plans, and pushes nothing:
#   cd <checkout of main, with a real dev/node_modules>; bash <this file> [another count.txt] [--rehearse]
# PYTHONPATH has to lead to brotli, as for release.py. It ends with the lines that come next.
set -euo pipefail
D="$(cd "$(dirname "$0")" && pwd -P)"; G() { command git -c core.fsmonitor=false -c core.hooksPath=/dev/null "$@"; }; TRY=""; for a in "$@"; do [ "$a" != --rehearse ] || TRY=1; done
[ -z "$(G status --short)" ] || { echo "STOPPED: the checkout is not clean"; exit 1; }; [ -d dev/node_modules/@fontsource ] || { echo "STOPPED: no typefaces in dev/node_modules"; exit 1; }
[ -n "$TRY" ] || { G fetch -q origin; [ "$(G branch --show-current)" = main ] && G merge-base --is-ancestor origin/main HEAD && G diff --quiet origin/main HEAD -- plugin || { echo "STOPPED: not on main, behind it, or the plugin differs"; exit 1; }; }
MADE=$(python3 -B "$D/make.py" "$@"); echo "$MADE"; S=$(sed -n 's/^SUBJECT //p' <<< "$MADE"); [ -n "$S" ]
python3 evals/build.py >/dev/null 2>&1; python3 evals/experiments_page.py | tail -1; python3 dev/readme_art.py >/dev/null; G restore -- evals/charts      # on a Mac the same charts come out with other numbers in the file
NEW=$(G ls-files -o --exclude-standard); [ -z "$NEW" ] || { echo "STOPPED: a file that git does not know: $NEW"; exit 1; }
G add -u; G commit -qm "$S" -m "Co-Authored-By: Claude Opus 5.6 <noreply@anthropic.com>"
python3 -B -c 'import sys; sys.path.insert(0,"dev"); import release; good,say=release.scan(); print("scan:",say.split("\n")[0]); sys.exit(not good)'
python3 -B dev/release_audit.py | grep -E "0\.2\.136|newest|without being" || true
C=$(G rev-parse HEAD); echo "0.2.136 is $C, not pushed. Next:"; echo "  python3 -B dev/test_docs.py; git restore -- evals/charts"; echo "  git push origin $C:refs/heads/ci/0.2.136      and wait until it is green"; echo "  python3 dev/release.py ship \"$(G log -1 --format=%s | sed 's/"/\\"/g')\""
