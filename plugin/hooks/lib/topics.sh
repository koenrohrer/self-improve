# self-improve helper, one part: which topics a request is about. Small, because the prompt hook reads it at every request; the counting is in track.sh. si.sh loads it and says for which commands.

topic_hit() {  # is the request (flat2, words between blanks) about the topic kname: it has its name, or two of its telling words (kwords)? The caller has case switched off
  # A word counts with or without a plural s ("postmortem" for the topic postmortems), and once: a keys file written before 0.2.64 may still hold both forms.
  local kw khits=0 kdone=" "
  [[ $flat2 == *" $kname "* || $flat2 == *" ${kname//-/ } "* || $flat2 == *" ${kname}s "* || $flat2 == *" ${kname%s} "* ]] && return 0
  for kw in $kwords; do
    [[ $kdone != *" ${kw%s} "* ]] && [[ $flat2 == *" $kw "* || $flat2 == *" ${kw}s "* || $flat2 == *" ${kw%s} "* ]] && { khits=$((khits + 1)); kdone+="${kw%s} "; }
  done
  [ "$khits" -ge 2 ]
}
track_came() {  # the end of the prompt hook (its variables): write down what this request was about: came, what the hook has named itself, and the loaded topics. No program is started
  read_lines "$SI/track.keys"; [ -n "$flat2" ] || [ "${#L[@]}" = 0 ] || flat_words; shopt -s nocasematch
  kwords=" ${L[*]} "; for kname in $flat2 =; do [ "$kname" = "=" ] && L=(); [[ $kwords == *[$' \t-']"${kname%[sS]}"[$' \ts-']* ]] && break; done        # no word of the request is in the file at all: done
  for kline in "${L[@]}"; do
    kname="${kline%%$'\t'*}"; kwords="${kline#*$'\t'}"
    [[ $kname != */* || $cwd/ == "${kname%CLAUDE.local.md}"* ]] && topic_hit || continue        # notes of one repo count there only
    [[ $kname == */* ]] || [ -f "$RULES/$kname.md" ] && came+=$'\t'"$kname"        # the file asked for last: a look at one is slow on Windows
  done
  shopt -u nocasematch
  [ -n "$came" ] && [ -d "$SI" ] && is_date "$T" && printf '%s\n' "$T$came" >> "$SI/track.new" 2>/dev/null
}
