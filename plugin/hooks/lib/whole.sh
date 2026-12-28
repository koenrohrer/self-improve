# self-improve helper, one part: what belongs to one note, its words and the indented lines behind it. si.sh loads it and says for which commands.
fact_text() {  # fact_text LINE -> FT = the fact without its leading "- " and its closing "(2026-12, told by user)"
  FT="${1#- }"
  local re='^(.*'"$INK"')[[:space:]]*\(20[0-9][0-9]-[0-9][0-9], (told by user[^)]*|found by Claude[^)]*)\)[[:space:]]*$'
  [[ $FT =~ $re ]] && FT="${BASH_REMATCH[1]}"
  return 0
}
whole_notes() {  # whole_notes [1]: in L, a note that goes on in indented lines right behind it becomes one line, its source at the end; TALL[i] = how many lines of the file entry i is, nothing for one. With 1, or BARE_NOTES set, every line with a dash is a note; otherwise an indented list belongs only to a line in the fact format, since the list may be the user's own
  local BARE_NOTES="${1:-$BARE_NOTES}" l t n=-1 open=0 out=() src
  TALL=(); printf -v t '%s\n' "${L[@]}"; [[ $t == *$'\n'[[:blank:]]* ]] || return 0      # nearly every file: no indented line, each entry is one line
  for l in "${L[@]}"; do
    if [ "$open" = 1 ] && [[ $l == [[:blank:]]*[![:space:]]* ]]; then
      t="${l#"${l%%[![:space:]]*}"}"
      if [[ $t != [-*+][[:space:]]* ]] || is_fact "${out[$n]}"; then
        fact_text "${out[$n]}"; src="${out[$n]#"- $FT"}"; [ "$src" != "${out[$n]}" ] || src=""
        out[$n]="${out[$n]%"$src"} ${t%"${t##*[![:space:]]}"}$src"; TALL[$n]=$((TALL[$n] + 1)); continue
      fi
    fi
    n=$((n + 1)); out[$n]="$l"; TALL[$n]=1; open=0; [[ $l != -[[:space:]]*[![:space:]]* ]] || open=1
  done
  L=(${out[@]+"${out[@]}"})
}
whole_from() { local a="$1"; L=("$@"); whole_notes; whole=""; [ "${L[0]}" = "$a" ] || { fact_text "${L[0]}"; whole="$FT"; }; return 0; }  # whole_from LINE...: whole = the words of the note in the first line with the lines it goes on in, or nothing when it does not
