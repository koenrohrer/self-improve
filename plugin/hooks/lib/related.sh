# self-improve helper, one part: which topics that are not loaded a request is about, also when it says so in other words than the notes do. si.sh loads it and says for which commands.
# Claude gives such words when it saves a note (--alone, --with). They stand beside the notes in $RELATED and never in them, one line per note: topic,
# telling words, supporting words, the note. A line goes when its note goes, however that happened, so nothing of a removed note stays.
# A telling word counts two, a supporting one and the note's own words one, and it takes four within one note.
stems() {  # stems TEXT -> OUT: its words without their endings, so that "merged" meets "merging", each once, a blank around each. What is kept and what a request says go through it alike
  local LC_ALL=C IFS=$' \t\n' w p; OUT=" "; set -f          # C: only plain letters matter, and in other languages a-z may hold more. Word by word: see flat_words
  for w in $1; do for p in ${w//[^A-Za-z0-9_]/ }; do
    case "$p" in *[sS][sS]) ;; ???*[iI][nN][gG]) p="${p%???}" ;; ???*[eE][dD]|???*[eE][sS]) p="${p%??}" ;; ???*[sSeE]) p="${p%?}" ;; esac
    [[ $OUT == *" $p "* ]] || OUT+="$p "
  done; done; set +f
}

# --- For a request
cold_fit() {  # the topics the request (flat2) is about -> knames: the one that fits best, two when they fit equally well
  local LC_ALL=C kline kname kwords kw khits kdone kbest=2 topics=" " fits=" " names=() got=()
  shopt -s nocasematch          # and C above: names and key words are plain letters, and a long request takes many times as long to search in UTF-8
  [ -f "$COLD/.related" ] && related_fit
  read_lines "$COLD/.keys"; knames=()
  for kline in "${L[@]}"; do
    kname="${kline%%$'\t'*}"; kwords="${kline#*$'\t'}"
    [ -n "$kname" ] && [ -f "$COLD/$kname.md" ] || continue
    khits=0; kw="${kname%%-*}"
    # a word counts with or without a plural s ("postmortem" for the topic postmortems). What all forms begin with is looked for first: in a long request each search counts
    if [[ $flat2 == *" ${kw%s}"* ]] && [[ $flat2 == *" $kname "* || $flat2 == *" ${kname//-/ } "* || $flat2 == *" ${kname}s "* || $flat2 == *" ${kname%s} "* ]] && named_well; then khits=99
    else
      # two of its key words name a topic
      kdone=" "         # a keys file written before 0.2.64 may still hold both forms of a word: count the word once
      for kw in $kwords; do
        [[ $flat2 == *" ${kw%s}"* && $kdone != *" ${kw%s} "* ]] || continue
        [[ $flat2 == *" $kw "* || $flat2 == *" ${kw}s "* || $flat2 == *" ${kw%s} "* ]] && { khits=$((khits + 1)); kdone+="${kw%s} "; [ "$khits" = 2 ] && break; }
      done
      [ "$khits" = 2 ] || khits=0
      [[ $fits == *" $kname:"* ]] && for kw in $fits; do [ "${kw%:*}" = "$kname" ] && [ "${kw##*:}" -gt "$khits" ] && khits="${kw##*:}"; done
    fi
    [ "$khits" -gt "$kbest" ] && { kbest="$khits"; knames=(); }
    [ "$khits" = "$kbest" ] && [ "${#knames[@]}" -lt 2 ] && knames+=("$kname")
    [ "$kbest" = 99 ] && [ "${#knames[@]}" = 2 ] && break
  done
  shopt -u nocasematch
}
named_well() {  # the request holds the name kname. That is enough for a topic without other words; else two more of its words have to be there: "airflow" may be about a fan
  [[ $topics == *" $kname "* ]] || return 0
  local w n k=0; stems "${kname//-/ }"
  for w in "${got[@]}"; do
    [[ $OUT == *" ${w%%=*} "* ]] && continue
    for n in ${w#*=}; do [ "${names[${n%[-+]}]}" = "$kname" ] && { k=$((k + 1)); break; }; done
  done
  [ "$k" -ge 2 ]
}
related_fit() {  # looks the request up in the index below -> names: the topic of each note, topics: those of which every note has words, got: "word=notes" for each word found, fits: "topic:score" of each note with four or more
  local IFS=$' \t\n' line c w n re at=()
  stems "${flat2:0:2000}"; IFS=$'\n'
  for line in $(< "$COLD/.related"); do          # not read: Git Bash reads byte by byte, 40 ms for 120 notes
    IFS=' '
    if [ -z "${names[0]}" ]; then names=($line); for n in "${names[@]}"; do [[ $n == *! ]] || topics+="$n "; done; names=("${names[@]%!}"); continue; fi
    c="${line:0:1}"; [[ $OUT == *" $c"* ]] || continue
    for w in $OUT; do
      [[ $w == "$c"* && $line == *" $w="* ]] || continue
      re=" $w=([^;]*);"; [[ $line =~ $re ]] || continue
      got+=("$w=${BASH_REMATCH[1]}")
      for n in ${BASH_REMATCH[1]}; do case "$n" in *+) n="${n%+}"; at[$n]=$((${at[$n]:-0} + 2)) ;; *-) ;; *) at[$n]=$((${at[$n]:-0} + 1)) ;; esac; done
    done
  done
  for n in "${!at[@]}"; do [ "${at[$n]}" -ge 4 ] && fits+="${names[$n]}:${at[$n]} "; done
}

# --- When notes are written
related_add() {  # related_add TOPIC TELLING SUPPORTING NOTE: one line for RNEW. The note's own words support it as well, so that a request may mix them with the others
  local LC_ALL=C w own="" a
  shopt -s nocasematch
  for w in ${4//[^A-Za-z0-9_]/ }; do
    [ "${#w}" -ge 4 ] && ! [[ $w =~ ^[0-9_]+$ || $STOP_WORDS == *" $w "* || " $1 ${1//-/ } " =~ \ (${w%s}|${w}s?)\  ]] && own+=" $w"
  done
  stems "$2"; a="$OUT"; stems "$3$own"
  shopt -u nocasematch
  RNEW+=("$1"$'\t'"$a"$'\t'"$OUT"$'\t'"$4")
}
# The hook has a few milliseconds, so it reads an index of the topics that are not loaded, $COLD/.related: first the topic of each note, with a ! when
# the topic has notes without words, then a line per first letter with, for each word, the numbers of its notes: + behind a number where the word is a
# telling one, - where it is a supporting one of more than ten topics. Such a word says nothing about the note, only that the topic's name is meant.
RELATED_INDEX='BEGIN { FS = "\t" }
{ name[NR] = $1; have[$1]++; all[$1] = $4; for (p = 2; p <= 3; p++) { m = split(tolower($p), w, " "); for (i = 1; i <= m; i++) { k = w[i]
    if ((k, NR) in had) continue
    had[k, NR] = 1; if (!((k, $1) in of)) { of[k, $1] = 1; topics[k]++; one[k] = one[k] " " NR - 1 "-" }
    if (p == 2) at[k] = at[k] " " NR - 1 "+"; else with[k] = with[k] " " NR - 1 } } }
END { for (i = 1; i <= NR; i++) printf " %s%s", name[i], (have[name[i]] < all[name[i]] ? "!" : ""); print " "
  for (k in topics) line[substr(k, 1, 1)] = line[substr(k, 1, 1)] " " k "=" at[k] (topics[k] > 10 ? one[k] : with[k]) ";"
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
mode_related() {  # the notes that are not loaded and have no such words yet, for the notes check
  local f name line n=0 all=""
  read_lines "$RELATED"; printf -v all '%s\n' "${L[@]}"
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
