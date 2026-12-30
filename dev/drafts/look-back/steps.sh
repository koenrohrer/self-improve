# where the time of `sessions --worked` goes: steps.sh HOME (made-up sessions from sessions.py)
export HOME="$1" USERPROFILE="$1"; TIMEFORMAT="%R s"; S=plugin/hooks
cp $S/lib/sessions.sh "$1/s.sh"; . "$1/s.sh"
F=("$1"/.claude/projects/*/*.jsonl); echo "${#F[@]} files, bash $BASH_VERSION"
echo "awk alone"; time worked_pairs "${F[@]}" > "$1/pairs"; wc -l < "$1/pairs"
echo "awk, only the first tests of a line"; time LC_ALL=C awk 'index($0, "\"isSidechain\":true") { next } index($0, "\"type\":\"tool_result\"") { n++ } END { print n }' "${F[@]}"
echo "grep before it"; time LC_ALL=C grep -h -e '"name":"Bash"' -e '"type":"tool_result"' "${F[@]}" | wc -l
echo "reading the pairs, regex for a long value"; time while IFS= read -r l; do IFS=$'\t' read -r a b c d e <<< "$l"; [[ $c$d$e =~ (^|[^A-Za-z0-9+=])([A-Za-z0-9+=]{24,}) ]]; done < "$1/pairs"
echo "all of it"; time "$BASH" $S/si.sh sessions --days 8 --worked > "$1/out"
echo "the guard on 40 lines, once"; grep '^- failed' "$1/out" | head -40 > "$1/forty"; time "$BASH" -c 'j="$(cat "$1")"; cd plugin/hooks; set --; printf "%s" "${#j}"' _ "$1/forty"
export PS4='+${SECONDS} ${FUNCNAME[0]}:${LINENO} '; "$BASH" -x $S/si.sh sessions --days 8 --worked 2>&1 >/dev/null | awk '/^\++[0-9]+ [a-z_]+:/ { split($1, a, "+"); s = $1; gsub(/\+/, "", s); d = s - last; if (d > 0) c[prev] += d; last = s; prev = $2 } END { for (k in c) print c[k], k }' | sort -rn | head
