# which letters the class of own_bare takes, per language: bash letters.sh
p="[^]["$' \t\n\v\f\r'"!\"#\$&'()*;<>?\\^\`{|}]"
one() { local h="$1" c; printf -v c '%b' "$h"; [[ $c =~ ^($p)+$ ]] || printf ' %s' "$2"; }
echo "bash $BASH_VERSION $OSTYPE LANG=${LANG-unset} LC_ALL=${LC_ALL-unset}"
printf 'plain signs taken: '; for ((i=1;i<128;i++)); do printf -v h '\\x%02x' $i; printf -v c '%b' "$h"; [[ $c =~ ^($p)$ ]] && printf %s "$c"; done | LC_ALL=C tr -d '\001-\037\177'; echo
printf 'single bytes missed:'; for ((i=128;i<256;i++)); do printf -v h '\\x%02x' $i; one "$h" "$h"; done; echo
printf 'letters missed:'
one '\xc3\xa9' e-acute; one 'e\xcc\x81' e+U+0301; one '\xe3\x82\xab' ka; one '\xe3\x82\x99' U+3099; one '\xe3\x82\xab\xe3\x82\x99' ka+U+3099; one '\xe3\x82\xac' ga; one 'caf\xe3\x82\xab' caf-ka; one '\xe0\xa4\x95\xe0\xa4\xbf' devanagari-ki; one '\xe0\xb8\x81\xe0\xb8\xb4' thai; one '\xf0\x9f\x98\xa1' emoji; one '\xf0\x9f\x91\x8d\xf0\x9f\x8f\xbd' emoji+skin; one '\xe2\x80\x8d' ZWJ; one '\xc2\x85' U+0085; one '\xe2\x80\x83' em-space; one '\xe3\x80\x80' ideographic-space; echo
