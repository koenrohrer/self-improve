# self-improve helper, one part: which notes are loaded in every session and which wait until they are needed. si.sh loads it and says for which commands.

# ---------- two layers of notes ----------
# Every file in the rules folder is loaded into every session, so what sits there has a budget
# (`loaded_notes`, 3,000 characters; 0 switches this off). When the notes outgrow it, whole topic files
# move to $COLD, the one written longest ago first. Working style, conventions and about-me stay: they apply to
# every request. An index in the rules folder lists what was moved, with a few words per topic, and the
# prompt hook names a topic's file when a request mentions the topic. A `pin: <topic>` line in the
# settings keeps a topic loaded.
STOP_WORDS=' about above after again always also another before being below between both cannot could does doing done down during each either every from have having here into just like more most must need needs never only other over same should some such than that their them then there these they this those through under until very were what when where which while with without would your will goes gets only uses used using make makes made named name names called lives comes come holds hold file files line lines told user found claude check repo repos rule rules '
topic_keys() {  # topic_keys FILE TOPIC -> KEYS = up to 10 telling words from the file's notes, NFACTS = how many notes
  local line w n low picked seen=" $2 ${2//-/ } "
  KEYS=""; NFACTS=0
  read_lines "$1"
  for line in "${L[@]}"; do
    is_fact "$line" || continue
    NFACTS=$((NFACTS + 1))
    fact_text "$line"
    if (( BASH_VERSINFO[0] >= 4 )); then low="${FT,,}"; else low="$(printf '%s' "$FT" | tr '[:upper:]' '[:lower:]')"; fi
    low="${low//[^a-z0-9_]/ }"
    picked=0
    for w in $low; do
      [ "${#w}" -ge 4 ] || continue
      [[ $w =~ ^[0-9_]+$ ]] && continue
      [[ $STOP_WORDS == *" $w "* || $seen == *" $w "* ]] && continue
      # the singular and the plural of one word are one word: keeping both spends two of the ten on it, and a
      # request that holds it once would count as holding two of the topic's words
      [[ $seen == *" ${w}s "* || $seen == *" ${w%s} "* ]] && continue
      seen+="$w "; KEYS+="${KEYS:+ }$w"; picked=$((picked + 1))
      [ "$picked" -ge 3 ] && break
    done
  done
  n=0; low=""
  for w in $KEYS; do n=$((n + 1)); [ "$n" -le 10 ] && low+="${low:+ }$w"; done
  KEYS="$low"
}
write_index() {  # rewrite the index of topics that are not loaded; no such topics, no index
  # The index loads in every session too, so it has a bound of its own: the topics written most recently get
  # a line with their count and a few words, up to about 1,200 characters of such lines; the rest are listed
  # by name. The prompt hook still knows every topic's words (the .keys file), whatever the index spells out.
  local f first name W2=() keys=() short n w order line full=0 rest=""
  order="$(ls -t "$COLD" 2>/dev/null)"       # newest first
  while IFS= read -r line; do
    line="${line%$'\r'}"
    [[ $line == *.md ]] || continue
    f="$COLD/$line"
    [ -f "$f" ] || continue
    IFS= read -r first < "$f" || true
    [[ $first == *"$MARK"* ]] || continue
    name="${line%.md}"
    topic_keys "$f" "$name"
    [ "$NFACTS" -gt 0 ] || { rm -f "$f" 2>/dev/null; continue; }
    keys+=("$name"$'\t'"$KEYS")
    if [ "$full" -le 1200 ]; then
      short=""; n=0
      for w in $KEYS; do n=$((n + 1)); [ "$n" -le 5 ] && short+="${short:+, }$w"; done
      line="- $name ($NFACTS): $short"
      W2+=("$line"); full=$((full + ${#line} + 1))
    else
      rest+="${rest:+, }$name"
    fi
  done <<< "$order"
  if [ "${#W2[@]}" = 0 ]; then rm -f "$INDEX" "$COLD/.keys" 2>/dev/null; return 0; fi
  [ -n "$rest" ] && W2+=("" "Saved longer ago, listed by name only: $rest.")
  W=("$INDEX_MARK" "# More of your notes, kept out of the session until needed" "Each line is a topic with saved notes: its name, how many, and a few of their words; topics saved longer ago are listed by name only, at the end. Before you work on one of these topics, read \`~/.claude/self-improve/notes/<topic>.md\` (\`%USERPROFILE%\\.claude\\...\` on Windows). Those notes hold like the ones that are loaded." "" "${W2[@]}")
  write_file "$INDEX"
  W=("${keys[@]}"); write_file "$COLD/.keys"
}
# Other words for a note, given when it is saved: what a request may say that needs the note and shares no word with it.
# They stand beside the notes and never in them. A line goes when its note goes, however that happened, so nothing of a removed note stays.
related_add() {  # related_add TOPIC TELLING SUPPORTING NOTE: one line for RNEW. The note's own words support it as well, so that a request may mix them with the others
  local w own="" a
  shopt -s nocasematch
  for w in ${4//[^A-Za-z0-9_]/ }; do
    [ "${#w}" -ge 4 ] && ! [[ $w =~ ^[0-9_]+$ || $STOP_WORDS == *" $w "* || " $1 ${1//-/ } " =~ \ (${w%s}|${w}s?)\  ]] && own+=" $w"
  done
  shopt -u nocasematch
  stems "$2"; a="$OUT"; stems "$3$own"
  RNEW+=("$1"$'\t'"$a"$'\t'"$OUT"$'\t'"$4")
}
# The prompt hook has a few milliseconds, so it does not read these lines but an index of the topics that are not loaded, $COLD/.related: first the
# topic of each note, then a line per first letter with, for each word, the numbers of its notes, a + behind the number where the word is a telling one.
# A supporting word that stands beside more than ten topics says nothing and is left out.
RELATED_INDEX='BEGIN { FS = "\t" }
{ names = names " " $1; for (p = 2; p <= 3; p++) { m = split(tolower($p), w, " "); for (i = 1; i <= m; i++) { k = w[i]
    if ((k, NR) in had) continue
    had[k, NR] = 1; if (!((k, $1) in of)) { of[k, $1] = 1; topics[k]++ }
    if (p == 2) at[k] = at[k] " " NR - 1 "+"; else with[k] = with[k] " " NR - 1 } } }
END { print names " "; for (k in topics) { s = at[k] (topics[k] > 10 ? "" : with[k]); if (s != "") line[substr(k, 1, 1)] = line[substr(k, 1, 1)] " " k "=" s ";" }
  for (c in line) print c line[c] }'
related_notes() {  # put the lines of RNEW into $RELATED, drop those whose note is gone, and write the index
  [ -f "$RELATED" ] || [ "${#RNEW[@]}" -gt 0 ] || return 0
  local tab=$'\t' line name fact new last="" body="" old=() keep=() cold=()
  read_lines "$RELATED"; old=("${L[@]}")
  for line in "${old[@]}" "${RNEW[@]}"; do
    name="${line%%$tab*}"; fact="${line#*$tab*$tab*$tab}"
    for new in "${RNEW[@]}"; do [ "$line" != "$new" ] && [ "$name$tab$fact" = "${new%%$tab*}$tab${new#*$tab*$tab*$tab}" ] && continue 2; done      # given again
    if [ "$name" != "$last" ]; then
      last="$name"; read_lines "$RULES/$name.md"; [ -f "$RULES/$name.md" ] || read_lines "$COLD/$name.md"
      printf -v body '%s\n' "${L[@]}"
    fi
    [[ $body == *"- $fact (20"* ]] || continue
    keep+=("$line"); [ -f "$RULES/$name.md" ] || cold+=("${line%"$tab$fact"}")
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
layer_notes() {  # move topics out of, or back into, the folder that loads in every session
  local budget f first name total=0 names=() sizes=() body pins=" " line i order re='^[[:space:]]*-?[[:space:]]*pin:[[:space:]]*([A-Za-z0-9_-]+)'
  setting loaded_notes 3000; budget="$V"
  [[ $budget =~ ^[0-9]{1,6}$ ]] || budget=3000
  budget=$((10#$budget))
  MOVED_OUT=(); LAYER_BUDGET="$budget"      # for the caller: which topics this call moved out of the loaded notes
  for line in "${SET[@]}"; do [[ $line =~ $re ]] && pins+="${BASH_REMATCH[1]} "; done
  # a pinned topic, and every topic when the budget is switched off, comes back
  for f in "$COLD"/*.md; do
    [ -f "$f" ] || continue
    name="${f##*/}"; name="${name%.md}"
    if { [ "$budget" = 0 ] || [[ $pins == *" $name "* ]]; } && [ ! -e "$RULES/$name.md" ]; then mv -f "$f" "$RULES/$name.md" 2>/dev/null; fi
  done
  local a b
  for f in "$COLD"/*.md; do
    [ -f "$f" ] || continue
    name="${f##*/}"
    [ -f "$RULES/$name" ] || continue
    IFS= read -r first < "$RULES/$name" || true
    [[ $first == *"$MARK"* ]] || continue
    read_lines "$RULES/$name"; a=("${L[@]}")
    read_lines "$f"; b=("${L[@]}")
    W=("${a[@]}")
    for line in "${b[@]}"; do
      is_fact "$line" || continue
      i=0; for body in "${a[@]}"; do [ "$body" = "$line" ] && i=1; done
      [ "$i" = 0 ] && W+=("$line")
    done
    write_file "$RULES/$name" && rm -f "$f" 2>/dev/null
  done
  if [ "$budget" -gt 0 ]; then
    for f in "$RULES"/*.md; do
      [ -f "$f" ] || continue
      IFS= read -r first < "$f" || true
      [[ $first == *"$MARK"* ]] || continue
      body="$(<"$f")"; total=$((total + ${#body}))
      name="${f##*/}"; name="${name%.md}"
      case "$name" in working-style|working-style-notes|conventions|conventions-notes|about-me|about-me-notes) continue ;; esac
      [[ $pins == *" $name "* ]] && continue
      [ -e "$COLD/$name.md" ] && continue
      names+=("$name"); sizes+=("${#body}")
    done
    if [ -f "$INDEX" ]; then body="$(<"$INDEX")"; total=$((total + ${#body})); fi
    if [ "$total" -gt "$budget" ] && [ "${#names[@]}" -gt 0 ]; then
      mkdir -p "$COLD" 2>/dev/null
      order="$(ls -tr "$RULES" 2>/dev/null)"       # oldest first
      while IFS= read -r line; do
        [ "$total" -gt "$budget" ] || break
        line="${line%$'\r'}"; name="${line%.md}"
        for (( i = 0; i < ${#names[@]}; i++ )); do
          if [ "${names[$i]}" = "$name" ]; then
            mv -f "$RULES/$name.md" "$COLD/$name.md" 2>/dev/null && { total=$((total - ${sizes[$i]})); MOVED_OUT+=("$name"); }
            break
          fi
        done
      done <<< "$order"
    fi
  fi
  local keepW=("${W[@]}") keepL=("${L[@]}")
  if [ -d "$COLD" ] || [ -f "$INDEX" ]; then write_index; fi
  related_notes
  W=("${keepW[@]}"); L=("${keepL[@]}")
  return 0
}
