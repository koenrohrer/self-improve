# self-improve helper, one part: the history of changes to notes, and undo. si.sh loads it and says for which commands.

# ---------- the history of changes, and undo ----------
# One block per changed line in $HIST: "@ID DATE OP LINE UNDOES WHERE", then the old line behind "-" and the new one
# behind "+". OP is add, replace or remove; LINE counts from 0; UNDOES is the change this one took back, or 0; WHERE is
# a topic, or the path of a CLAUDE.local.md. The lines of one command share its ID. A file that a removal emptied stands
# in the block behind " ", so that it can come back as it was, and behind "=" its form (file_form), when it has one.
hist_load() { read_lines "$HIST"; HI=("${L[@]}"); HMAX=0; local l; for l in "${HI[@]}"; do [[ $l =~ ^@([0-9]+)\  ]] && HMAX="${BASH_REMATCH[1]}"; done; return 0; }
hist_save() {  # hist_save [FILE]: append the blocks in HNEW, keep the last 100 changes
  local l keep=() low=$((HMAX - 99)) on=1
  for l in "${HI[@]}" "${HNEW[@]}"; do
    [[ $l =~ ^@([0-9]+)\  ]] && { on=1; [ "${BASH_REMATCH[1]}" -lt "$low" ] && on=0; }
    [ "$on" = 1 ] && keep+=("$l")
  done
  W=("${keep[@]}"); write_file "${1:-$HIST}" "" ${1:+new} && HNEW=()
}
hist_read() {  # hist_read -> one entry per block: HID HDATE HOP HLINE HUND HWHERE HOLD HADD HREST HFORM; HGONE holds the ids taken back
  HID=(); HDATE=(); HOP=(); HLINE=(); HUND=(); HWHERE=(); HOLD=(); HADD=(); HREST=(); HFORM=()
  local l n=-1 i re='^@([0-9]+) ([0-9-]+) (add|replace|remove) ([0-9]+) ([0-9]+) (.*)$'
  for l in "${HI[@]}"; do
    if [[ $l =~ $re ]]; then
      n=$((n + 1)); HID+=("${BASH_REMATCH[1]}"); HDATE+=("${BASH_REMATCH[2]}"); HOP+=("${BASH_REMATCH[3]}"); HLINE+=("${BASH_REMATCH[4]}"); HUND+=("${BASH_REMATCH[5]}"); HWHERE+=("${BASH_REMATCH[6]}"); HOLD+=(""); HADD+=(""); HREST+=(""); HFORM+=("")
    elif [ "$n" -ge 0 ]; then
      case "$l" in =*) HFORM[$n]="${l#=}" ;; -*) HOLD[$n]="${l#-}" ;; +*) HADD[$n]="${l#+}" ;; ' '*) HREST[$n]+="${l# }"$'\n' ;; esac
    fi
  done
  HGONE=" "
  for (( i = n; i >= 0; i-- )); do [ "${HUND[$i]}" != 0 ] && [[ $HGONE != *" ${HID[$i]} "* ]] && HGONE+="${HUND[$i]} "; done
  return 0
}
mode_history() {  # history [N]: the last N changes, the newest first
  local max="${1:-10}" i seen=0 last="" what
  [[ $max =~ ^[0-9]+$ ]] || max=10
  hist_load; hist_read
  [ "${#HID[@]}" -gt 0 ] || { echo "No change is recorded yet. Changes are recorded since 0.2.121, when they were made with the note command."; return 0; }
  for (( i = ${#HID[@]} - 1; i >= 0; i-- )); do
    [ "${HID[$i]}" = "$last" ] || { seen=$((seen + 1)); [ "$seen" -gt "$max" ] && break; last="${HID[$i]}"; }
    fact_text "${HADD[$i]:-${HOLD[$i]}}"; what="$FT"
    [ "${HOP[$i]}" = replace ] && { fact_text "${HOLD[$i]}"; what+=" (was: $FT)"; }
    echo "${HID[$i]}  ${HDATE[$i]}  ${HOP[$i]}  ${HWHERE[$i]##*/}  $what$([ "${HUND[$i]}" != 0 ] && printf '  [undoes %s]' "${HUND[$i]}")$([[ $HGONE == *" ${HID[$i]} "* ]] && printf '  [undone]')"
  done
  echo "To take one back: undo <number>. Without a number: the latest that still stands."
}
undo_file() {  # undo_file WHERE -> f, shown, name of the caller: the file a change was made in, where it lives now
  if [[ $1 == */* ]]; then f="$1"; shown="CLAUDE.local.md"; name="CLAUDE.local.md"
  else note_target "$1"; f="$NT_FILE"; shown="$NT_SHOWN"; name="$NT_NAME"; fi
}
undo_counts() {  # does change j, made after change i in the same file, still count? One that was taken back since, and the undo of it, cancel out (i, j and want of the caller)
  [ "${HWHERE[$j]}" = "${HWHERE[$i]}" ] && [ "${HUND[$j]}" -le "$want" ] && [[ $HGONE != *" ${HID[$j]} "* ]]
}
mode_undo() {  # undo [ID] [--session ID] [--answer WORDS]: take back one change; the undo is a change of its own, so it can be undone as well
  local want="" given="" sid="" answer="" mode i j k pos f shown name line n=-1 T0 ids=() cur=() done_=() old new ops=() olds=() at="" as="" miss="" cut="" logs=() TO=() BODY=() FORMS=() GONE=() SAYS=() WHERE=() UNSENT=""
  while [ $# -gt 0 ]; do case "$1" in --session) sid="${2:-}"; shift ;; --answer) answer="${2:-}"; shift ;; "") ;; *) want="$1"; given="$1" ;; esac; shift; done
  [[ $want =~ ^[0-9]*$ ]] || { echo "Use: undo, or undo <number> with a number that history shows."; return 2; }
  today; T0="$T"
  note_lock || { echo "Not undone: another session is writing notes and did not finish. Try again."; return 1; }
  trap note_unlock EXIT; undo_mend
  [ -z "$WAITS" ] || { echo "Not undone: an undo before this one still waits for$WAITS, which could not be written. It is finished as soon as that works; until then nothing else is taken back. Say so in one line."; note_unlock; return 1; }
  [ -n "$want" ] || [ "${#MENDED[@]}" = 0 ] || { note_unlock; echo "An undo that was cut short before is finished now. Nothing older was taken back; for that, undo is asked for again."; for line in "${MENDED[@]}"; do echo "$line"; done; return 0; }      # asked again after a stop: that undo is done now, and no older change goes with it
  hist_load; hist_read; load_settings; one_place; setting mode auto; mode="$V"
  if [ -z "$want" ]; then
    for (( i = ${#HID[@]} - 1; i >= 0; i-- )); do [ "${HUND[$i]}" = 0 ] && [[ $HGONE != *" ${HID[$i]} "* ]] && { want="${HID[$i]}"; break; }; done
    [ -n "$want" ] || { echo "Not undone: no change is left that could be taken back."; note_unlock; return 0; }
  fi
  for (( i = ${#HID[@]} - 1; i >= 0; i-- )); do [ "${HID[$i]}" = "$want" ] && ids+=("$i"); done
  [ "${#ids[@]}" -gt 0 ] || { echo "Not undone: there is no change $want. history shows them."; note_unlock; return 0; }
  [[ $HGONE == *" $want "* ]] && { echo "Not undone: change $want has been taken back already."; note_unlock; return 0; }
  for i in "${ids[@]}"; do                               # all of the command or nothing: every line it wrote has to be there still
    [[ ${HOLD[$i]}${HADD[$i]} == *"(not repeated:"* ]] && { echo "Not undone: the old line of change $want was not kept, because it looked like it held a secret or could not be checked for one."; note_unlock; return 0; }
    [ "${HOP[$i]}" = remove ] && continue
    undo_file "${HWHERE[$i]}"; read_lines "$f"; k=0
    for line in "${L[@]}"; do [ "$line" = "${HADD[$i]}" ] && k=1; done
    [ "$k" = 1 ] || { fact_text "${HADD[$i]}"; echo "Not undone: \"$FT\" is not in $shown any more as it was saved. It was changed or removed since; history shows what came after change $want."; note_unlock; return 0; }
    # in ask mode a session takes back what the user told only when they said so. Typed by the user in a terminal, there is no session
    if [ "$mode" = ask ] && [ -n "$sid${CLAUDE_CODE_SESSION_ID:-}${CLAUDECODE:-}" ] && own_line "${HADD[$i]}"; then
      own_asked "$answer" "$sid" "${HADD[$i]}" "${name%.md}" undo "$given" || { own_shown "${HADD[$i]}"; echo "Not undone: the user told you this line, and in ask mode it goes only when they say so: \"$FT\" ($shown). $WHY"; note_unlock; return 0; }
    fi
  done
  for i in "${ids[@]}"; do                               # what comes back is checked like a new fact, and so is what else was in a file that is gone
    [ -n "${HOLD[$i]}" ] || continue
    cur=("${HOLD[$i]}"); undo_file "${HWHERE[$i]}"
    if [ "${HOP[$i]}" = remove ] && [ ! -f "$f" ]; then
      for (( j = i; j < ${#HID[@]}; j++ )); do [ -n "${HREST[$j]}" ] && undo_counts && cur[1]="${HREST[$j]}"; done
    fi
    new="the line that would come back"
    for line in "${cur[@]}"; do
      note_secret "$line"; k=$?; [ "$k" != 2 ] || { setting secret_guard on; [ "$V" != off ] || k=1; }
      case "$k" in
        0) echo "Not undone: $new looks like it contains $KIND. A secret value is never saved. Tell the user in one line."; note_unlock; return 0 ;;
        2) echo "Not undone: the check for secrets did not answer, and nothing is saved unchecked. Tell the user in one line; /self-improve:doctor finds the cause."; note_unlock; return 0 ;;
      esac
      new="the note itself did not come back either, because another line of its file"
    done
  done
  HNEW=(); HMAX=$((HMAX + 1))
  track_write "$HERE"
  # An undo that is stopped halfway has to leave nothing half done. So what takes long comes first and all of it in memory: the guard on each line that goes, which may
  # hold a secret too, then the files as they will be. They are written at the end in one go, with the history right behind them
  for i in "${ids[@]}"; do OLD=""; [ -z "${HADD[$i]}" ] || old_line "${HADD[$i]}"; olds[$i]="$OLD"; done
  for i in "${ids[@]}"; do                               # the last line of the command first
    undo_file "${HWHERE[$i]}"
    if [ "$f" != "$at" ]; then
      [ -z "$at" ] || undo_keep
      at="$f"; as="$shown"; WHERE+=("${HWHERE[$i]}"); cut=""; miss=""; [ -f "$f" ] || miss=1; file_form "$f"; read_lines "$f"; W=("${L[@]}")
    fi
    # where the line stands now: later changes to the same file have moved it
    pos="${HLINE[$i]}"
    for (( j = i + 1; j < ${#HID[@]}; j++ )); do
      [ "${HID[$j]}" != "$want" ] && undo_counts || continue
      case "${HOP[$j]}" in add) [ "${HLINE[$j]}" -le "$pos" ] && [ "${HUND[$j]}" != 0 ] && pos=$((pos + 1)) ;; remove) [ "${HLINE[$j]}" -lt "$pos" ] && pos=$((pos - 1)) ;; esac
    done
    cur=("${W[@]}"); old="${HOLD[$i]}"; new="${HADD[$i]}"; OLD="${olds[$i]}"; k=-1
    if [ "${HOP[$i]}" != remove ]; then                  # the line has to be there as it was written
      if [ "${cur[$pos]:-}" = "$new" ]; then k="$pos"
      else for (( j = 0; j < ${#cur[@]}; j++ )); do [ "${cur[$j]}" = "$new" ] && k="$j"; done; fi
    fi
    W=()
    case "${HOP[$i]}" in
      add)
        for (( j = 0; j < ${#cur[@]}; j++ )); do [ "$j" = "$k" ] || W+=("${cur[$j]}"); done
        cut=1; hist_add remove "$k" "$want" "${HWHERE[$i]}" "$OLD" "" ;;
      replace)
        W=("${cur[@]}"); W[$k]="$old"
        n=-1; line="${HUND[$i]}"                         # the correction is taken back; when the change was itself an undo, it counts again
        for (( j = i - 1; j >= 0; j-- )); do [ "${HID[$j]}" = "$line" ] && [ "$line" != 0 ] && { n=$((-n)); line="${HUND[$j]}"; }; done
        ops+=("$n" "$new" "$old")
        hist_add replace "$k" "$want" "${HWHERE[$i]}" "$OLD" "$old"; sync_gone "${HWHERE[$i]}" "$OLD" "$old" ;;
      remove)
        if [ -n "$miss" ] && [ "$shown" != CLAUDE.local.md ]; then      # a removal emptied the file and took it away: this one or a later one, which kept what else was in it
          k=-1; for (( j = i; j < ${#HID[@]}; j++ )); do [ -n "${HREST[$j]}" ] && undo_counts && k="$j"; done
          if [ "$k" = -1 ]; then note_head "$name"; cur=("${HEADING[@]}"); pos="${#cur[@]}"
          else cur=(); while IFS= read -r line; do cur+=("$line"); done <<< "${HREST[$k]%$'\n'}"; FORM="${HFORM[$k]}"; fi
        fi; miss=""
        [ "$pos" -gt "${#cur[@]}" ] && pos="${#cur[@]}"
        W=("${cur[@]:0:$pos}" "$old" "${cur[@]:$pos}")
        hist_add add "$pos" "$want" "${HWHERE[$i]}" "" "$old" ;;
    esac
    if [ -n "$new" ]; then fact_text "$OLD"; else fact_text "$old"; fi; n="$FT"
    case "${HOP[$i]}" in
      add) done_+=("Undone: no longer saved: $n -> $shown") ;;
      remove) done_+=("Undone: saved again: $n -> $shown") ;;
      replace) fact_text "$old"; done_+=("Undone: \"$n\" is \"$FT\" again -> $shown") ;;
    esac
    logs+=("- $T0 $name: undid change $want ($n)")
  done
  undo_keep
  while IFS= read -r line; do [ -z "$line" ] || done_+=("$line"); done <<< "$UNSENT"      # what sync leaves behind is said also when a later command finishes this undo
  undo_write || { echo "Not undone: ${SAYS[$i]} could not be written."; note_unlock; return 1; }
  printf '%s\n' "${logs[@]}" >> "$LOG" 2>/dev/null
  layer_notes; [ "${#ops[@]}" -gt 0 ] || ops=(tidy "" ""); track_write "$HERE" "${ops[@]}"
  for line in "${done_[@]}"; do echo "$line"; done
  [ -z "$WAITS" ] || echo "But not yet in$WAITS: it could not be written, another program may hold it. The next save or undo finishes that; until then undo takes back nothing else. Say so in one line."
  [ -n "$WAITS" ] || undo_drop; note_unlock                                 # only now: stopped before this, undo asked again must not take back an older change
}
undo_keep() {  # the file $at is done in W: what it will be goes to TO, BODY, FORMS, GONE and SAYS of the caller; WHERE has its name in the history
  local l b="" g=""
  [ -n "$cut" ] && note_gone "$at" "$as" && { g=1; hist_rest; }
  for l in "${W[@]}"; do b+="$l"$'\n'; done
  TO+=("$at"); BODY+=("$b"); FORMS+=("$FORM"); GONE+=("$g"); SAYS+=("$as")
}
undo_write() {  # the files and the history as one. All of it is laid beside the notes first; from the moment undo.to stands there with its last line, "end", the undo holds, and whoever has the lock next brings it to its end. False, with i, when a file could not be written
  local line to=()
  for (( i = 0; i < ${#TO[@]}; i++ )); do
    [ -z "${GONE[$i]}" ] || { to+=("d ${WHERE[$i]}"); continue; }
    W=(); [ -z "${BODY[$i]}" ] || while IFS= read -r line; do W+=("$line"); done <<< "${BODY[$i]%$'\n'}"
    to+=("w ${WHERE[$i]}"); { [ ! -e "${TO[$i]}" ] || [ -r "${TO[$i]}" ]; } && write_file "$SI/undo.$i" "${FORMS[$i]}" new || { undo_drop; return 1; }
  done
  i=0; hist_save "$HIST.next" || { undo_drop; return 1; }
  trap '' HUP INT TERM                                   # note_unlock lets them through again
  for line in "${done_[@]}"; do to+=("s $line"); done      # and what the reply says
  W=("${to[@]}" end); write_file "$SI/undo.to" "" new || { undo_drop; return 1; }
  undo_mend now || { i=0; return 1; }
}
undo_drop() { local l; for l in "$SI/undo.to" "$HIST.next" "$SI"/undo.*; do [ ! -e "$l" ] || rm -f "$l" 2>/dev/null; done; return 0; }
undo_mend() {  # bring the undo in undo.to to its end; without that file, what lies there was never begun and goes. What changes notes calls it right behind note_lock, before anything is read. "now": by the undo itself
  # MENDED: what there is to say of one that was finished here. WAITS: the files that could not be written; the list stays for them. False when the first one could not be, by the undo itself: nothing was done then
  MENDED=(); WAITS=""; WAITF="|"
  [ -e "$SI/undo.to" ] || { undo_drop; return 0; }
  local W=() L=() to=() f shown name line q n
  read_lines "$SI/undo.to"; to=("${L[@]}"); q=$((${#to[@]} - 1))
  [ "$q" -gt 0 ] && [ "${to[$q]}" = end ] && unset "to[$q]" || { undo_drop; return 0; }
  for (( q = 0; q < ${#to[@]}; q++ )); do
    [[ ${to[$q]} != s* ]] || { MENDED+=("${to[$q]#s }"); continue; }
    undo_file "${to[$q]#? }"
    [ -z "${1:-}" ] && [ "$f" -nt "$SI/undo.to" ] && continue      # changed by hand since the undo was stopped: that stays
    if [[ ${to[$q]} == d* ]]; then rm -f "$f" 2>/dev/null; [ -e "$f" ] || continue
    else
      [ -e "$SI/undo.$q" ] || continue                   # in place already
      [ -d "${f%/*}" ] || mkdir -p "${f%/*}" 2>/dev/null; name="$f"
      n=0; while [ -L "$f" ] && [ "$n" -lt 20 ]; do n=$((n + 1)); line="$(readlink "$f")" && [ -n "$line" ] || break; case "$line" in /*|[A-Za-z]:*) f="$line" ;; *) f="${f%/*}/$line" ;; esac; done      # a link stays one, as in write_file
      mv -f "$SI/undo.$q" "$f" 2>/dev/null && continue; f="$name"
    fi
    [ "$q${1:-}" != 0now ] || { undo_drop; return 1; }
    WAITS+="${WAITS:+,} $shown"; WAITF+="$f|"
  done
  if [ ! -e "$HIST.next" ]; then :
  elif [ -L "$HIST" ]; then read_lines "$HIST.next"; W=("${L[@]}"); write_file "$HIST"
  else mv -f "$HIST.next" "$HIST" 2>/dev/null; fi
  [ ! -e "$HIST.next" ] || rm -f "$HIST.next"             # it could not be written; later it would be too old
  [ -n "${1:-}$WAITS" ] || undo_drop                     # mode_undo has more to do and drops it at its end
  return 0
}
hist_add() {  # hist_add OP LINE UNDOES WHERE OLD NEW: one block for HNEW; NP_REST is what a removal left of an emptied file
  HNEW+=("@$HMAX $T $1 $2 $3 $4"); [ "$1" != add ] && HNEW+=("-$5"); [ "$1" != remove ] && HNEW+=("+$6")
  if [ "$1" = remove ]; then hist_rest; else NP_REST=(); NP_FORM=""; fi
}
hist_rest() {  # what a removal left of an emptied file, behind its block
  local l; for l in "${NP_REST[@]}"; do HNEW+=(" $l"); done; [ -z "$NP_FORM" ] || HNEW+=("=$NP_FORM"); NP_REST=(); NP_FORM=""
}
note_put() {  # note_put FILE SHOWN: write W, or take the file away
  if note_gone "$1" "$2"; then rm -f "$1" 2>/dev/null; return 0; fi
  write_file "$1" "$FORM"
}
note_gone() {  # note_gone FILE SHOWN: a topic file with nothing left in W but its title goes away, and that stands in NP_REST. Words of the user's own keep it, and a link stays: its file would keep the note
  local l; NP_REST=(); NP_FORM=""; NP_N=0
  for l in "${W[@]}"; do is_fact "$l" && NP_N=$((NP_N + 1)); done
  if [ "$NP_N" = 0 ] && [ "$2" != CLAUDE.local.md ] && [ ! -L "$1" ] && ! own_words "${W[@]}"; then NP_REST=("${W[@]}"); NP_FORM="$FORM"; return 0; fi
  return 1
}
old_line() {  # old_line LINE -> OLD: a line that goes, for the log and the reply; one that looks like it holds a secret is not repeated.
  # Also when the user has switched the guard off: that lets Claude write a value, it does not ask for copies of one that goes.
  local -x SECRET_GUARD_IGNORE_SETTINGS=1
  OLD="$1"; note_secret "$1"
  case $? in 0) OLD="(not repeated: the line looked like it contained $KIND)"; forget "$1" ;; 2) OLD="(not repeated: the secret guard could not check the line)" ;; esac
  return 0
}
forget() {  # forget LINE: takes a secret's line out of what the log and the history (HI, saved by the caller) still say from the time it was written
  local l done_ W=() i FT
  for l in "$SI/told.cache" "$PAGE"; do [ ! -f "$l" ] || : > "$l"; done 2>/dev/null      # both are made anew from the notes: the first when a request needs it, the page at the end of this turn
  fact_text "$1"; [ -n "$FT" ] || return 0
  read_lines "$LOG"
  for l in "${L[@]}"; do
    done_=""; while [[ $l == *"$FT"* ]]; do done_+="${l%%"$FT"*}$OLD"; l="${l#*"$FT"}"; done
    W+=("$done_$l")
  done
  [ "${#W[@]}" -gt 0 ] && write_file "$LOG"
  for (( i = 0; i < ${#HI[@]}; i++ )); do l="${HI[$i]}"; [[ $l == *"$FT"* ]] && HI[$i]="${l%%"$FT"*}$OLD${l#*"$FT"}"; done
  return 0
}
note_head() {  # note_head FILENAME -> HEADING: the first lines of a new topic file
  local title
  case "$1" in
    working-style.md) title="# Working style" ;;
    about-me.md)      title="# About me: what I prefer and avoid, whatever the task or repo" ;;
    conventions.md)   title="# Conventions" ;;
    *) title="${1%.md}"; title="${title%-notes}"; title="${title//-/ }"
       if (( BASH_VERSINFO[0] >= 4 )); then title="${title^}"; else title="$(printf '%s' "${title:0:1}" | tr '[:lower:]' '[:upper:]')${title:1}"; fi
       title="# $title: how we use it" ;;
  esac
  HEADING=("<!-- $MARK -->" "$title")
}
