P="$1/hooks"; D=$(mktemp -d); cp "$P/lib/topics.sh" "$D/t.sh"; for i in 1 2 3 4 5 6 7 8; do printf 'topic%s\tgateway invoice ledger cluster schema retry webhook tenant region budget\n' $i; done > "$D/k"
eval "$(sed -n '/^read_lines() /,/^}/p' "$P/si.sh")"; type read_lines | head -3
LIB="$D"; load() { local p; for p in "$@"; do [ -f "$LIB/$p.sh" ] && . "$LIB/$p.sh" || return 1; done; }
t() { local a=$EPOCHREALTIME i n=300; for (( i = 0; i < n; i++ )); do eval "$2"; done; local b=$EPOCHREALTIME; echo "$1: $(( (${b/[.,]/} - ${a/[.,]/}) / n )) us"; }
flat2=" add a verbose flag to the export command and a test for it "; SI="$D"
for r in 1 2 3; do
t "nothing" ":"
t "[ -f ] on it" '[ -f "$D/t.sh" ]'
t "load topics" 'load t'
t "the same text by eval" 'eval "$TXT"'
t "read keys" 'read_lines "$D/k"'
read_lines "$D/k"; t "word step" 'kwords=" ${L[*]} "; shopt -s nocasematch; for kname in $flat2 =; do [[ $kwords == *[$'"' \t-'"']"${kname%[sS]}"[$'"' \ts-'"']* ]] && break; done; shopt -u nocasematch'
TXT="$(cat "$D/t.sh")"
done
