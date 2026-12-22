# the step "is any word of the request in the file at all" must never say no where a topic would have been hit
eval "$(sed -n '/^topic_hit() {/,/^}/p' plugin/hooks/lib/prompt.sh)"; RANDOM=7
W=(gateway invoices ledger class process retry webhook data-loader region sso bus vendor pay_roll ci k8s replicas bucket)
hits=0 bad=0 no=0; shopt -s nocasematch
for (( n = 0; n < 20000; n++ )); do
  L=(); for i in 1 2 3; do k=""; for j in 1 2 3 4; do k+=" ${W[RANDOM % 17]}"; done; L+=("${W[RANDOM % 17]}"$'\t'"${k# }"); done
  flat2=" "; for i in 1 2 3; do w="${W[RANDOM % 17]}"; case $((RANDOM % 5)) in 0) w+=s ;; 1) w="${w%s}" ;; 2) w="${w//-/ }" ;; 3) w="${w^^}" ;; esac; flat2+="$w  "; done
  any=0; for kline in "${L[@]}"; do kname="${kline%%$'\t'*}"; kwords="${kline#*$'\t'}"; topic_hit && any=1; done
  kwords=" ${L[*]} "; for kname in $flat2 =; do [ "$kname" = "=" ] && L=(); [[ $kwords == *[$' \t-']"${kname%[sS]}"[$' \ts-']* ]] && break; done
  hits=$((hits + any)); [ "${#L[@]}" = 0 ] && { no=$((no + 1)); [ $any = 1 ] && { bad=$((bad + 1)); echo "SKIPPED: $flat2 | $kwords"; }; }
done
echo "requests 20000, about a topic $hits, skipped $no, wrongly skipped $bad"; [ $bad = 0 ]
