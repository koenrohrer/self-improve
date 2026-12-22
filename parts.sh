# times the parts of the added work, 200 times each
P=plugin/hooks; d="$(mktemp -d)"; TIMEFORMAT='%R s / 200'
eval "$(sed -n '/^read_lines() {/,/^}/p' $P/si.sh)"; eval "$(grep '^flat_words' $P/lib/prompt.sh)"; eval "$(sed -n '/^topic_hit() {/,/^}/p' $P/lib/prompt.sh)"
W=(gateway invoice ledger cluster schema retry webhook tenant region budget vendor payroll sandbox metric replica bucket quota digest scanner router)
for i in 0 1 2 3 4 5 6 7; do k=""; for j in 0 1 2 3 4 5 6 7 8 9; do k+=" ${W[$(( (i * 3 + j) % 20 ))]}"; done; printf 'topic%s\t%s\n' $i "${k# }"; done > "$d/keys"
prompt="add a verbose flag to the export command and a test for it"; unset LC_ALL
echo "bash $BASH_VERSION, LANG=${LANG:-}"
echo -n "read_lines: "; time for (( n = 0; n < 200; n++ )); do read_lines "$d/keys"; done
echo -n "read whole: "; time for (( n = 0; n < 200; n++ )); do IFS= read -r -d '' all < "$d/keys"; done
echo -n "missing file: "; time for (( n = 0; n < 200; n++ )); do [ -f "$d/none" ]; done
echo -n "flat_words: "; time for (( n = 0; n < 200; n++ )); do flat_words; done
loop() { for kline in "${L[@]}"; do kname="${kline%%$'\t'*}"; kwords="${kline#*$'\t'}"; topic_hit; done; }
echo -n "topics, case off: "; shopt -s nocasematch; time for (( n = 0; n < 200; n++ )); do loop; done; shopt -u nocasematch
echo -n "topics, case on: "; time for (( n = 0; n < 200; n++ )); do loop; done
gate() { local w; hit=0; for w in $flat2; do w="${w%s}"; [[ $all == *[$' \t\n-']"$w"[$' \t\ns-']* ]] && { hit=1; break; }; done; }
echo -n "gate, case off: "; shopt -s nocasematch; time for (( n = 0; n < 200; n++ )); do gate; done; shopt -u nocasematch; echo "gate says $hit"
echo -n "append: "; time for (( n = 0; n < 200; n++ )); do printf 'x\n' >> "$d/new"; done
