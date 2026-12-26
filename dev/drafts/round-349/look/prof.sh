# where the time goes on a Mac: prof.sh PLUGIN FILE
sed '/^find_in_parts() {/,$d' "$1/hooks/secret-guard.sh" > /tmp/fn.sh; . /tmp/fn.sh; t=$(cat "$2"); TIMEFORMAT="%U+%S"
echo "bash $BASH_VERSION LANG=$LANG LC_ALL=$LC_ALL $1"
lap() { printf '%s: ' "$1"; shift; time { for i in 1 2 3 4 5 6 7 8 9 10; do eval "$1"; done; } ; }
N='pass|pwd|secret|token|key|credential|auth|verifier|salt|nonce|seed|(^|[^a-z])(pw|pat)'
exec 2>&1
lap find 'find_secret "$t"'; lap round 'OUT=$t; unwrap_round "$t"'
lap gate 're="([:=][[:space:]]*|[[:space:]]is[[:space:]]+)\\("; [[ $t =~ $re ]]'
lap named 'shopt -s nocasematch; [[ $t =~ $N ]]; shopt -u nocasematch'
lap split 'IFS=$'"'\\n'"'; set -f; a=(${t//$'"'\\n\\n'"'/$'"'\\n.\\n'"'}); set +f; unset IFS'
lap lines-case 'shopt -s nocasematch; for p in "${a[@]}"; do case $p in *pass*|*pwd*|*secret*|*token*|*key*|*credential*|*auth*|*verifier*|*salt*|*nonce*|*seed*|pw*|pat*|*[!a-z]pw*|*[!a-z]pat*) : ;; esac; done; shopt -u nocasematch'
lap lines-regex 'shopt -s nocasematch; for p in "${a[@]}"; do [[ $p =~ $N ]]; done; shopt -u nocasematch'
LC_ALL=C; lap lines-case-C 'shopt -s nocasematch; for p in "${a[@]}"; do case $p in *pass*|*pwd*|*secret*|*token*|*key*|*credential*|*auth*|*verifier*|*salt*|*nonce*|*seed*|pw*|pat*|*[!a-z]pw*|*[!a-z]pat*) : ;; esac; done; shopt -u nocasematch'
lap round-C 'OUT=$t; unwrap_round "$t"'; lap find-C 'find_secret "$t"'
