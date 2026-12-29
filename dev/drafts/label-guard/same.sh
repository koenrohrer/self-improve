# same.sh PLUGIN < texts separated by NUL -> HIDE
ROOT="$1"; eval "$(sed -n '/^jstr() {/,/^}/p;/^jsub() {/,/^}/p' "$ROOT/hooks/si.sh")"; . "$ROOT/hooks/lib/whole.sh"
T=(); while IFS= read -r -d '' t; do T+=("$t"); done; guard_each "${T[@]}"; echo "$? $HIDE"
