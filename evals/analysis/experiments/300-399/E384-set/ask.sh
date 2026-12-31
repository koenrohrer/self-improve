# ask.sh PLUGIN [N] < texts separated by NUL -> for each what the guard finds, or "-". With N the texts are asked N times over and nothing is told: for the time
exit() { :; }; . "$1/hooks/secret-guard.sh" < /dev/null > /dev/null 2>&1; unset -f exit
eval "$(sed -n '/^jstr() {/,/^}/p;/^jsub() {/,/^}/p' "$1/hooks/si.sh")"; . "$1/hooks/lib/whole.sh"
SECRET_GUARD_IGNORE_SETTINGS=1; T=(); while IFS= read -r -d '' t; do T+=("$t"); done
if [ -n "$2" ]; then for ((n = 0; n < $2; n++)); do for t in "${T[@]}"; do SECONDS=0; find_in_parts "$t"; done; done
else for t in "${T[@]}"; do imp_judge "$t"; echo "${KIND:--}"; done; fi
