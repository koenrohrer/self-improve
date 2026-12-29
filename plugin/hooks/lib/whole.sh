# self-improve helper, one part: what belongs to one note, its words and the indented lines behind it. si.sh loads it and says for which commands.
fact_text() {  # fact_text LINE -> FT = the fact without its leading "- " and its closing "(2026-12, told by user)"
  FT="${1#- }"
  local re='^(.*'"$INK"')[[:space:]]*\(20[0-9][0-9]-[0-9][0-9], (told by user[^)]*|found by Claude[^)]*)\)[[:space:]]*$'
  [[ $FT =~ $re ]] && FT="${BASH_REMATCH[1]}"
  return 0
}
whole_notes() {  # whole_notes [1]: in L, a note that goes on in indented lines right behind it becomes one line, its source at the end; TALL[i] = how many lines of the file entry i is, nothing for one; PART[i] = all of them as they stand in the file, for the check for secrets: some words in front of a password on one line can make the guard let through what it refuses on a line of its own. With 1, or BARE_NOTES set, every line with a dash is a note; otherwise an indented list belongs only to a line in the fact format, since the list may be the user's own
  local BARE_NOTES="${1:-$BARE_NOTES}" l t n=-1 open=0 out=() src
  TALL=(); PART=(); printf -v t '%s\n' "${L[@]}"; [[ $t == *$'\n'[[:blank:]]* ]] || return 0      # nearly every file: no indented line, each entry is one line
  for l in "${L[@]}"; do
    if [ "$open" = 1 ] && [[ $l == [[:blank:]]*[![:space:]]* ]]; then
      t="${l#"${l%%[![:space:]]*}"}"
      if [[ $t != [-*+][[:space:]]* ]] || is_fact "${out[$n]}"; then
        [ "${TALL[$n]}" -gt 1 ] || PART[$n]="${out[$n]}"$'\n'
        fact_text "${out[$n]}"; src="${out[$n]#"- $FT"}"; [ "$src" != "${out[$n]}" ] || src=""
        out[$n]="${out[$n]%"$src"} ${t%"${t##*[![:space:]]}"}$src"; TALL[$n]=$((TALL[$n] + 1)); PART[$n]+="$l"$'\n'; continue
      fi
    fi
    n=$((n + 1)); out[$n]="$l"; TALL[$n]=1; open=0; [[ $l != -[[:space:]]*[![:space:]]* ]] || open=1
  done
  L=(${out[@]+"${out[@]}"})
}
jtext() {  # jtext TEXT -> J as jstr sets it, with its line breaks; jstr alone makes blanks of them
  local l j=""
  while IFS= read -r l; do jstr "$l"; j+="${J:1:$((${#J} - 2))}\\n"; done <<< "$1"
  J="\"${j%\\n}\""
}
imp_judge() { jtext "$1"; SECONDS=0; KIND=""; find_in_escaped "${J:1:$((${#J} - 2))}" Write; [ -z "$KIND" ]; }      # the guard's own look at a text, as guard() takes it; false when it would refuse it
imp_plain() {  # imp_plain TEXT: true when a neighbour can't hide a secret in it. Only the guard's rules about the name of a secret read the words around it, and they
  # look only at a text with one of these words (word=1 in find_secret; dev/test_si.py compares the lists). Such texts are judged together, which is most of the time saved.
  local LC_ALL=C r=0      # as bytes: a sign that nobody sees could stand inside such a word
  [ "${#1}" -le 500 ] || return 1
  case $1 in *[!$' \n'-~]*|*[\\\<{]*) return 1 ;; esac
  shopt -s nocasematch; case $1 in *pass*|*pw*|*secret*|*token*|*key*|*credential*|*auth*|*verifier*|*salt*|*nonce*|*seed*|*pat*) r=1 ;; esac; shopt -u nocasematch
  return "$r"
}
imp_ask() {  # for each entry of CHK that the secret guard would refuse: its number and what it looks like; "done" at the end. Runs in a process of its own
  # Each text is judged alone: in one text with others, an open bracket further up can hide a secret from the guard. To start it once and not
  # for every text, its functions are read in; its last lines, which answer a hook, then find no input and must not end this process.
  # C_RAW: the lines as they stand in the file, for a text that was put together from several or has a heading in front: judged together and each alone too
  local i t many="" plain=() of=() DONE="" texts IFS=$' \t\n'
  exit() { :; }
  . "$ROOT/hooks/secret-guard.sh" < /dev/null > /dev/null 2>&1
  unset -f exit
  [ -n "$DONE" ] || return 1      # set in its last lines: all of it was read
  SECRET_GUARD_IGNORE_SETTINGS=1
  for i in "${CHK[@]}"; do
    t="${C_RAW[$i]:-}"; t="${t%$'\n'}"; texts=("${C_TEXT[$i]}"); [ -z "$t" ] || texts+=("$t")
    if [[ $t == *$'\n'* ]]; then while IFS= read -r t; do texts+=("$t"); done <<< "$t"; fi
    for t in "${texts[@]}"; do
      if imp_plain "$t"; then many+="$t"$'\n'; plain+=("$t"); of+=("$i"); continue; fi
      imp_judge "$t" || { echo "$i ${KIND:-a secret}"; break; }
    done
  done
  [ -z "$many" ] || imp_judge "$many" || for i in "${!plain[@]}"; do imp_judge "${plain[$i]}" || echo "${of[$i]} ${KIND:-a secret}"; done
  echo done
}
guard_each() {  # guard_each TEXT... -> HIDE: " 0 4 ", the numbers of those that the secret guard refuses, each judged alone; false, and all of them, when it did not answer. The user's switch for local saves does not count here
  local C_TEXT=('The token is gh''p_a1B2c3D4e5F6g7H8i9J0k1L2m3N4o5P6q7R8' "$@") C_RAW=() CHK l out; CHK=("${!C_TEXT[@]}")      # a guard that does not refuse this made-up token is not working
  out="$(imp_ask 2>/dev/null)"; HIDE=" "
  if [[ $out != "0 "*$'\n'done ]]; then for l in "${CHK[@]}"; do HIDE+="$l "; done; return 1; fi
  while IFS= read -r l; do [ "$l" = done ] || [ "${l%% *}" = 0 ] || HIDE+="$((${l%% *} - 1)) "; done <<< "$out"
}
