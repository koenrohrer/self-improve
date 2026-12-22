#!/bin/bash
# which last bytes 80..BF do the two ways of trimming cut? one line per way; lead bytes D7, E4 B8, F0 9F 98
echo "bash $BASH_VERSION $OSTYPE LANG=${LANG-unset} LC_ALL=${LC_ALL-unset}"
re='^(.*[^[:space:]])[[:space:]]*\(x\)[[:space:]]*$'
for lead in $'\xd7' $'\xe4\xb8' $'\xf0\x9f\x98'; do
  g=; r=; a=; c=; w=; h=
  for (( i = 128; i < 192; i++ )); do
    printf -v x '%x' $i; printf -v b "\\x$x"; t="ab$lead$b"
    l="$t"; l="${l%"${l##*[![:space:]]}"}"; [ "$l" = "$t" ] || g+=" $x"
    [[ "$t (x)" =~ $re ]] && [ "${BASH_REMATCH[1]}" = "$t" ] || r+=" $x"
    l="${t//[[:cntrl:]]/ }"; [ "$l" = "$t" ] || c+=" $x"
    l="$b tail"; l="${l#"${l%%[![:space:]]*}"}"; [ "$l" = "$b tail" ] || a+=" $x"
    read -r l <<< "$t"; [ "$l" = "$t" ] || w+=" $x"
    l=$(LC_ALL=C; l="$t"; l="${l%"${l##*[![:space:]]}"}"; [ "$l" = "$t" ] || printf ' %s' $x); h+="$l"
  done
  echo "lead $(printf %s "$lead" | od -An -tx1 | tr -d ' \n'): glob[$g] regex[$r] cntrl[$c] front[$a] read[$w] glob-in-C[$h]"
done
