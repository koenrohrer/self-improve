eval "$(sed -n '/^SCOPE=/,/^in_scope/p' "$1" | sed '$d')"
n=$(for i in $(seq 330); do printf '%s' '- a fact line about a tool, long enough to look like a real note (2026-12, told by user)\n'; done)
t='{"session_id":"s","transcript_path":"/home/kr/.claude/projects/-home-kr-proj/0b1c.jsonl","cwd":"/home/kr/proj","x":"'$n'"}'
QUICK="$SCOPE|$VARSCOPE|$INFOLDER"; Q2="\.claude|$VARSCOPE"
TIMEFORMAT=%R; f() { local i; for i in 1 2 3 4 5 6 7 8 9 10 11 12 13 14 15 16 17 18 19 20; do eval "$1"; done; }
shopt -s nocasematch
for c in ':' '[[ $t =~ $SCOPE ]]' '[[ $t == *.claude* ]]' '[[ $t =~ $VARSCOPE ]]' '[[ $t == *\$* ]]' '[[ $t =~ $INFOLDER ]]' '[[ $t =~ $QUICK ]]' '[[ $t =~ $SHORTPATH ]]' '[[ $t == *rules* ]]' '[[ $t == *rules* || $t == *skills* || $t == *self-improve* || $t == *memory* ]]'; do printf '%s  ' "$c"; time f "$c"; done
