# self-improve helper, one part: which topics that are not loaded a request is about, also when it says so in other words than the notes do. si.sh loads it and says for which commands.
# Claude gives eight such requests when it saves a note (--with). Their words stand beside the notes in $RELATED and never in them, one line per note: topic,
# a list that only 0.2.132 took, the words, the note. A line goes when its note goes, however that happened, so nothing of a removed note stays.
# A word counts the more, the fewer topics have it, and 100 points name a topic, more in a long request. The weights are in the index: see RELATED_INDEX.
stems() {  # stems TEXT -> OUT: its words without their endings, so that "merged" meets "merging", each once, a blank around each. What is kept and what a request says go through it alike
  local LC_ALL=C IFS=$' \t\n' w p; OUT=" "; set -f          # C: only plain letters matter, and in other languages a-z may hold more. Word by word: see flat_words
  for w in $1; do for p in ${w//[^A-Za-z0-9_]/ }; do
    case "$p" in *[sS][sS]) ;; ???*[iI][nN][gG]) p="${p%???}" ;; ???*[eE][dD]|???*[eE][sS]) p="${p%??}" ;; ???*[sSeE]) p="${p%?}" ;; esac
    [[ $OUT == *" $p "* ]] || OUT+="$p "
  done; done; set +f
}

# --- For a request
cold_fit() {  # the topics the request (flat2) is about -> knames: the one that fits best, two when they fit equally well
  local LC_ALL=C w kline kname kwords kw khits kdone kpts kbest=2 need=100 topics=" " fits=" " names=() got=()
  shopt -s nocasematch          # and C above: names and key words are plain letters, and a long request takes many times as long to search in UTF-8
  [ -f "$COLD/.related" ] && related_fit
  [ "${#got[@]}" -gt 12 ] && need=$((4 + 8 * ${#got[@]}))          # a long request holds many words, so it takes more of them: else nearly each one of 80 words would name a topic
  read_lines "$COLD/.keys"; knames=()
  for kline in "${L[@]}"; do
    kname="${kline%%$'\t'*}"; kwords="${kline#*$'\t'}"
    [ -n "$kname" ] && [ -f "$COLD/$kname.md" ] || continue
    khits=0; kpts=0; kw="${kname%%-*}"
    [[ $fits == *" $kname:"* ]] && for w in $fits; do [ "${w%:*}" = "$kname" ] && [ "${w##*:}" -gt "$kpts" ] && kpts="${w##*:}"; done
    # a word counts with or without a plural s ("postmortem" for the topic postmortems). What all forms begin with is looked for first: in a long request each search counts
    if [[ $flat2 == *" ${kw%s}"* ]] && [[ $flat2 == *" $kname "* || $flat2 == *" ${kname//-/ } "* || $flat2 == *" ${kname}s "* || $flat2 == *" ${kname%s} "* ]] && named_well; then khits=9999
    elif [ "$kpts" -ge "$need" ]; then khits="$kpts"
    elif [ "$kpts" -ge $((need * 11 / 20)) ] || [[ $topics != *" $kname "* ]]; then
      # two of its key words name a topic; one of which every note has other words needs 55 of the 100 points beside them
      kdone=" "         # a keys file written before 0.2.64 may still hold both forms of a word: count the word once
      for kw in $kwords; do
        [[ $flat2 == *" ${kw%s}"* && $kdone != *" ${kw%s} "* ]] || continue
        [[ $flat2 == *" $kw "* || $flat2 == *" ${kw}s "* || $flat2 == *" ${kw%s} "* ]] && { khits=$((khits + 1)); kdone+="${kw%s} "; [ "$khits" = 2 ] && break; }
      done
      [ "$khits" = 2 ] || khits=0
    fi
    [ "$khits" -gt "$kbest" ] && { kbest="$khits"; knames=(); }
    [ "$khits" = "$kbest" ] && [ "${#knames[@]}" -lt 2 ] && knames+=("$kname")
    [ "$kbest" = 9999 ] && [ "${#knames[@]}" = 2 ] && break
  done
  shopt -u nocasematch
}
named_well() {  # the request holds the name kname. That is enough for a topic without other words; else others of its words have to bring 55 of the 100 points: "airflow" may be about a fan
  [[ $topics == *" $kname "* ]] || return 0
  local w n v k=0; stems "${kname//-/ }"
  for w in "${got[@]}"; do
    [[ $OUT == *" ${w%%=*} "* ]] && continue
    v="${w#*=}"; for n in ${v#* }; do [ "${names[$n]}" = "$kname" ] && { k=$((k + ${v%% *})); break; }; done
  done
  [ "$k" -ge $((need * 11 / 20)) ]
}
related_fit() {  # looks the request up in the index below -> names: the topic of each note, topics: those of which every note has words, got: "word=points notes" for each word found, fits: "topic:points" of each topic with 55 or more
  local IFS=$' \t\n' line c w n v re at=() last="" max=0 sum=0
  stems "${flat2:0:2000}"; IFS=$'\n'
  for line in $(< "$COLD/.related"); do          # not read: Git Bash reads byte by byte, 40 ms for 120 notes
    IFS=' '
    if [ -z "${names[0]}" ]; then names=($line); for n in "${names[@]}"; do [[ $n == *! ]] || topics+="$n "; done; names=("${names[@]%!}"); continue; fi
    c="${line:0:1}"; [[ $OUT == *" $c"* ]] || continue
    for w in $OUT; do
      [[ $w == "$c"* && $line == *" $w="* ]] || continue
      re=" $w=([0-9 ]*);"; [[ $line =~ $re ]] || continue
      got+=("$w=${BASH_REMATCH[1]}")
      v="${BASH_REMATCH[1]}"; for n in ${v#* }; do at[$n]=$((${at[$n]:-0} + ${v%% *})); done
    done
  done
  # a topic has the points of its best note and a quarter of what its others have. Its notes stand together; the number after the last note closes the last topic
  for n in "${!at[@]}" "${#names[@]}"; do
    [ "${names[$n]}" = "$last" ] || { v=$(((3 * max + sum) / 4)); [ "$v" -ge 55 ] && fits+="$last:$v "; last="${names[$n]}"; max=0; sum=0; }
    ((v = at[n], sum += v, max = v > max ? v : max))
  done
}

# --- When notes are written
related_add() {  # related_add TOPIC WITH NOTE: one line for RNEW, without the small words. The note's own words count as well, so that a request may mix them with the others
  local LC_ALL=C w own=""
  shopt -s nocasematch
  for w in ${2//[^A-Za-z0-9_]/ }; do [[ $STOP_WORDS == *" $w "* ]] || own+=" $w"; done
  for w in ${3//[^A-Za-z0-9_]/ }; do
    [ "${#w}" -ge 4 ] && ! [[ $w =~ ^[0-9_]+$ || $STOP_WORDS == *" $w "* || " $1 ${1//-/ } " =~ \ (${w%s}|${w}s?)\  ]] && own+=" $w"
  done
  stems "$own"
  shopt -u nocasematch
  RNEW+=("$1"$'\t \t'"$OUT"$'\t'"$3")
}
# The hook has a few milliseconds, so it reads an index of the topics that are not loaded, $COLD/.related: first the topic of each note, one topic after the other,
# with a ! when the topic has notes without words, then a line per first letter with, for each word, its points and the numbers of its notes. The fewer of the
# topics (T) have a word, the more points; the second root keeps the hundred as hard to reach with three topics as with thirty. A word of more than four in five
# topics says nothing and is left out. One or two topics cannot show which words those are, so there the short ones go and the rest count as if there were eight.
RELATED_INDEX='BEGIN { FS = "\t" }
{ if (!have[$1]++) topic[++T] = $1; all[$1] = $4; words[$1, have[$1]] = tolower($2 " " $3) }
END { N = 0; for (t = 1; t <= T; t++) { of = topic[t]
    for (j = 1; j <= have[of]; j++) { printf " %s%s", of, (have[of] < all[of] ? "!" : ""); m = split(words[of, j], w, " ")
      for (i = 1; i <= m; i++) { k = w[i]; if ((k, N) in had) continue
        had[k, N] = 1; at[k] = at[k] " " N; if (last[k] != t) { last[k] = t; topics[k]++ } }
      N++ } }
  print " "; n = T < 3 ? 8 : T
  for (k in topics) { d = topics[k]; if (d > 2 ? d > T * 0.8 : T < 3 && length(k) < 4) continue
    c = substr(k, 1, 1); line[c] = line[c] " " k "=" int(19.205 * log(n / d + .5) ^ .6 / log(n + .5) ^ .2 + .5) at[k] ";" }
  for (c in line) print c line[c] }'
related_notes() {  # put the lines of RNEW into $RELATED, drop those whose note is gone, and write the index
  [ -f "$RELATED" ] || [ "${#RNEW[@]}" -gt 0 ] || return 0
  local tab=$'\t' line name fact new last="" body="" n=0 old=() keep=() cold=()
  read_lines "$RELATED"; old=("${L[@]}")
  for line in "${old[@]}" "${RNEW[@]}"; do
    name="${line%%$tab*}"; fact="${line#*$tab*$tab*$tab}"
    for new in "${RNEW[@]}"; do [ "$line" != "$new" ] && [ "$name$tab$fact" = "${new%%$tab*}$tab${new#*$tab*$tab*$tab}" ] && continue 2; done      # given again
    if [ "$name" != "$last" ]; then
      last="$name"; read_lines "$RULES/$name.md"; [ -f "$RULES/$name.md" ] || read_lines "$COLD/$name.md"
      printf -v body '%s\n' "${L[@]}"; n=0; for new in "${L[@]}"; do is_fact "$new" && n=$((n + 1)); done
    fi
    [[ $body == *"- $fact (20"* ]] || continue
    keep+=("$line"); [ -f "$RULES/$name.md" ] || cold+=("${line%"$fact"}$n")
  done
  if [ "${#keep[@]}" = 0 ]; then rm -f "$RELATED" 2>/dev/null; elif [ "${#RNEW[@]}" -gt 0 ] || [ "${#keep[@]}" != "${#old[@]}" ]; then W=("${keep[@]}"); write_file "$RELATED"; fi
  if [ "${#cold[@]}" -gt 0 ] && printf '%s\n' "${cold[@]}" | awk "$RELATED_INDEX" > "$SI/write.tmp.$$" 2>/dev/null; then mv -f "$SI/write.tmp.$$" "$COLD/.related" 2>/dev/null
  else rm -f "$COLD/.related" "$SI/write.tmp.$$" 2>/dev/null; fi
  RNEW=()
}
mode_related() {  # the notes that are not loaded and have no such words yet, or the lists of 0.2.132, for the notes check
  local f name line n=0 all=""
  read_lines "$RELATED"; for line in "${L[@]}"; do [[ $line == *$'\t \t'* ]] && all+="$line"$'\n'; done
  for f in "$COLD"/*.md; do
    [ -f "$f" ] || continue
    name="${f##*/}"; name="${name%.md}"; read_lines "$f"
    for line in "${L[@]}"; do
      is_fact "$line" || continue
      fact_text "$line"; [[ $all == *$'\t'"$FT"$'\n'* ]] && continue
      n=$((n + 1)); printf '%s\t%s\n' "$name" "$FT"
    done
  done
  [ "$n" -gt 0 ] || echo "Every note that is not loaded has its related words."
}
