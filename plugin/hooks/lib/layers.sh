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
  local line w n=0 low facts="" picked seen=" $2 ${2//-/ } "
  KEYS=""; NFACTS=0
  read_lines "$1"
  for line in "${L[@]}"; do
    is_fact "$line" || continue
    NFACTS=$((NFACTS + 1))
    fact_text "$line"; facts+="$FT"$'\n'
  done
  if (( BASH_VERSINFO[0] >= 4 )); then facts="${facts,,}"; else facts="$(printf '%s' "$facts" | tr '[:upper:]' '[:lower:]')"; fi      # once for the file: each start of tr takes some 3 ms
  while IFS= read -r low; do
    low="${low//[^a-z0-9_]/ }"
    picked=0
    for w in $low; do
      [ "${#w}" -ge 4 ] || continue
      [[ $w =~ ^[0-9_]+$ ]] && continue
      [[ $STOP_WORDS == *" $w "* || $seen == *" $w "* ]] && continue
      # the singular and the plural of one word are one word: keeping both spends two of the ten on it, and a
      # request that holds it once would count as holding two of the topic's words
      [[ $seen == *" ${w}s "* || $seen == *" ${w%s} "* ]] && continue
      seen+="$w "; KEYS+="${KEYS:+ }$w"; picked=$((picked + 1)); n=$((n + 1))
      [ "$n" -ge 10 ] && break 2
      [ "$picked" -ge 3 ] && break
    done
  done <<< "$facts"
}
told_follow() {  # told.cache holds told lines word for word: when one of the files it was made from has changed or is gone it is emptied, and the next request that needs it fills it
  local cache="$SI/told.cache" line="" f IFS='|'
  [ -s "$cache" ] || return 0
  IFS= read -r line < "$cache"
  set -f; for f in $line; do [ -f "$f" ] && ! newer "$f" "$cache" || { : > "$cache"; break; }; done 2>/dev/null; set +f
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
    [ "$NFACTS" -gt 0 ] || { for line in "${L[@]:1}"; do [[ -z $line || $line == "# "* ]] || continue 2; done; rm -f "$f" 2>/dev/null; continue; }      # words of the user's own in it: not listed, but never deleted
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
  W=("$INDEX_MARK" "# More of your notes, kept out of the session until needed" "Each line is a topic with saved notes: its name, how many, and a few of their words; topics saved longer ago are listed by name only, at the end. Before you work on one of these topics, read \`$SHOW/self-improve/notes/<topic>.md\` (\`%USERPROFILE%\\.claude\\...\` on Windows). Those notes hold like the ones that are loaded." "" "${W2[@]}")
  write_file "$INDEX"
  W=("${keys[@]}"); write_file "$COLD/.keys"
}
own_words() {  # own_words LINE...: the first of these that is no note, no title and not the first line of a notes file is the user's own -> true
  local l
  for l in "$@"; do [[ $l != *[![:space:]]* || $l == "# "* || $l == *"$MARK"* ]] || is_fact "$l" || return 0; done
  return 1
}
one_place() {  # with the lock held: a topic that lies in both notes folders is made one file first. A note taken out of one of them would come back from the other
  local i
  for i in "$COLD"/*.md; do [ -f "$i" ] && [ -f "$RULES/${i##*/}" ] || continue; layer_notes; break; done
}
own_run() {  # own_run K1 K2 FROM TO: what stands between two notes of the file that is joined, its entries K1 to K2-1 and lines FROM to TO-1, goes into W
  local i="$3" j="$4" k t at="$3" n
  if [ "$code" = 0 ]; then                                       # single lines: those that the other file has too are left out
    for (( k = $1; k < $2; k++ )); do
      n="${TALL[$k]:-1}"; at=$((at + n)); own_words "${L[$k]}" || continue
      for t in "${a[@]}"; do [ "$t" != "${L[$k]}" ] || continue 2; done
      W+=("${b[@]:$((at - n)):$n}")
    done
    return 0
  fi
  # with indented lines or a block of code in it: as it stands, blank lines too, or not at all when the other file has all of it
  while [ "$i" -lt "$j" ] && [[ ${b[$i]} != *[![:space:]]* ]]; do i=$((i + 1)); done
  while [ "$i" -lt "$j" ] && [[ ${b[$((j - 1))]} != *[![:space:]]* ]]; do j=$((j - 1)); done
  printf -v t '%s\n' "${b[@]:$i:$((j - i))}"
  [[ $have != *$'\n'"$t"* ]] || return 0
  [[ ${b[$i]} != [[:blank:]]* ]] || W+=("")                      # behind no note there, so behind none here
  W+=("${b[@]:$i:$((j - i))}")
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
  local a b k n at have code from was
  for f in "$COLD"/*.md; do
    [ -f "$f" ] || continue
    name="${f##*/}"
    [ -f "$RULES/$name" ] || continue
    IFS= read -r first < "$RULES/$name" || true
    [[ $first == *"$MARK"* ]] || continue
    # note by note, each with the indented lines behind it: two notes may go on in the same words, and a line put behind another note changes that one
    read_lines "$RULES/$name"; W=("${L[@]}"); printf -v have '%s\n' "" "${L[@]}"; whole_notes 1; a=("${L[@]}")
    read_lines "$f"; b=("${L[@]}"); whole_notes 1; at=0; from=0; code=0
    [[ ${b[0]:-} != *"$MARK"* ]] || from=1                       # the plugin's own head is there already
    while [ "$from" -lt "${#b[@]}" ] && [[ ${b[$from]} != *[![:space:]]* ]]; do from=$((from + 1)); done
    [[ ${b[$from]:-} != "# "* ]] || from=$((from + 1))
    was=$from
    for k in "${!L[@]}"; do
      line="${L[$k]}"; n="${TALL[$k]:-1}"; at=$((at + n))
      [ "$k" -ge "$was" ] || continue
      if ! is_fact "$line"; then [[ $line != [[:blank:]]*[![:space:]]* && $line != *'```'* ]] || code=1; continue; fi
      own_run "$was" "$k" "$from" "$((at - n))"; from=$at; was=$((k + 1)); code=0
      for body in "${a[@]}"; do [ "$body" != "$line" ] || continue 2; done
      W+=("${b[@]:$((at - n)):$n}")
    done
    own_run "$was" "${#L[@]}" "$from" "$at"
    [ -r "$f" ] && write_file "$RULES/$name" && rm -f "$f" 2>/dev/null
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
      [ -L "$f" ] && continue                                    # a link that names its file from where it lies would lead nowhere from there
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
