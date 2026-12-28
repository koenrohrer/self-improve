# self-improve helper, one part: notes left in ~/.claude although CLAUDE_CONFIG_DIR names another folder. si.sh loads it and says for which commands.

# Up to 0.2.138 the plugin saved in ~/.claude whatever that variable said, and Claude Code did not load it from there. Those notes may also belong
# to the user's other setup, without the variable. So nothing is moved: the user is asked, and a yes makes copies.
OLD_ASKED="$SI/old-notes.txt"      # "asked <day>", or "copied" or "left" once the user has answered
old_look() {  # -> OF: the old notes files that hold a note missing here; ON: how many such notes; OS: skills made by the plugin there and missing here
  local f line known=$'\n' n BARE_NOTES=1
  OF=(); ON=0; OS=()
  [ -n "$OLD" ] || return 1
  for f in "$RULES"/*.md "$COLD"/*.md; do [ -f "$f" ] || continue; read_lines "$f"; for line in "${L[@]}"; do known+="$line"$'\n'; done; done
  for f in "$OLD/rules"/*.md "$OLD/self-improve/notes"/*.md; do
    [ -f "$f" ] || continue
    read_lines "$f"; [[ ${L[0]:-} == *"$MARK"* ]] || continue
    n=0; for line in "${L[@]}"; do is_fact "$line" && [[ $known != *$'\n'"$line"$'\n'* ]] && n=$((n + 1)); done
    [ "$n" = 0 ] || { OF+=("$f"); ON=$((ON + n)); }
  done
  read_lines "$OLD/self-improve/log.md"
  for line in "${L[@]}"; do
    [[ $line =~ \ new\ skill\ ([a-z0-9][a-z0-9-]*) ]] || continue; f="${BASH_REMATCH[1]}"
    [ -f "$OLD/skills/$f/SKILL.md" ] && [ ! -e "$D/skills/$f" ] && [[ " ${OS[*]-} " != *" $f "* ]] && OS+=("$f")
  done
  [ "$ON" -gt 0 ] || [ "${#OS[@]}" -gt 0 ]
}
old_what() { OUT="$ON notes"; [ "${#OS[@]}" = 0 ] || OUT+=" and these skills: ${OS[*]},"; }
old_notes_say() {  # at a session's start: once a week until the user has answered
  local was=""
  [ -n "$OLD" ] || return 0
  [ ! -f "$OLD_ASKED" ] || IFS= read -r was < "$OLD_ASKED"
  case "$was" in copied*|left*) return 0 ;; "asked "*) add_days "${was#asked }" 7; [[ $T < $OUT ]] && return 0 ;; esac
  repo_off "$DIR" && return 0
  old_look || return 0
  old_what; printf 'asked %s\n' "$T" > "$OLD_ASKED" 2>/dev/null
  printf '%s\n' "self-improve: $OUT lie in $OLD, which Claude Code does not load while CLAUDE_CONFIG_DIR is set. Up to version 0.2.138 the plugin saved there by mistake; they may also belong to the user's other setup, without that variable. End your first reply in this session with one or two lines that say so and ask whether to copy them to $SHOW. Copy nothing before the user says yes. Then run \`bash \"$ROOT/hooks/si.sh\" old-notes copy\`; on a no, run it with \`leave\` in place of \`copy\`. The originals stay where they are either way."
}
old_skill_clear() {  # old_skill_clear NAME: does the secret guard find nothing in any file of the old skill? OUT = what it says. An answer that is missing or for fewer files is a no
  local f list=(); setting secret_guard on; [ "$V" != off ] || return 0
  while IFS= read -r -d '' f; do list+=("$f"); done < <(find "$OLD/skills/$1/" -type f -print0 2>/dev/null)
  OUT="the check for secrets gave no answer for all of its files"; [ "${#list[@]}" -gt 0 ] || return 1
  f="$(bash "$ROOT/hooks/secret-guard.sh" --scan "${list[@]}" 2>/dev/null)"
  case "$f" in "secret guard scan: nothing that looks like a secret in ${#list[@]} files") return 0 ;; *"secret guard scan: "*" places that look like a secret"*) OUT="${f%$'\n'*}" ;; esac
  return 1
}
mode_old_notes() {  # old-notes [copy|leave]
  local what="${1:-}" f line name shown text topic known n=0 k new=() cur=() held=0 left=0 made=() files clear=" "
  [ -n "$OLD" ] || { echo "Nothing to do: Claude Code uses ~/.claude here."; return 0; }
  today; load_settings
  case "$what" in
    "") if old_look; then old_what; echo "$OUT lie in $OLD and not in $SHOW:"; for f in "${OF[@]}"; do echo "  $f"; done; for f in "${OS[@]}"; do echo "  $OLD/skills/$f"; done
        else echo "No note lies in $OLD that is missing in $SHOW."; fi; return 0 ;;
    leave) mkdir -p "$SI" 2>/dev/null; W=("left $T"); write_file "$OLD_ASKED" && echo "Nothing was copied. The notes in $OLD stay as they are, and the user is not asked again."; return ;;
    copy) ;; *) echo "Use: old-notes, old-notes copy, or old-notes leave."; return 2 ;; esac
  is_date "$T" || { echo "Nothing copied: the date could not be read."; return 1; }
  mkdir -p "$RULES" "$SI" 2>/dev/null
  old_look      # the skills are looked at before the lock is taken: a long one takes longer than another session waits
  for f in "${OS[@]}"; do old_skill_clear "$f" && clear+="$f " || { left=1; echo "Not copied: the skill $f, because it looks like it holds a secret or could not be checked. Tell the user where, never the value: $OUT"; }; done
  note_lock || { echo "Nothing copied: another session is writing notes and did not finish. Try again."; return 1; }
  trap note_unlock EXIT; undo_mend; [ -z "$WAITS" ] || { echo "Nothing copied: an undo still waits for$WAITS, which could not be written. Try again."; return 1; }
  old_look || { note_unlock; echo "No note lies in $OLD that is missing in $SHOW."; return 0; }
  files=("${OF[@]}"); hist_load; HMAX=$((HMAX + 1)); HNEW=(); [ -f "$LOG" ] || : > "$LOG"
  local BARE_NOTES=1
  for f in "${files[@]}"; do
    topic="${f##*/}"; topic="${topic%.md}"; note_target "$topic"; name="$NT_NAME"; shown="$NT_SHOWN"
    read_lines "$NT_FILE"; cur=("${L[@]}"); [ -f "$NT_FILE" ] || { note_head "$name"; cur=("${HEADING[@]}"); }
    file_form "$NT_FILE"; known=$'\n'; for line in "${cur[@]}"; do known+="$line"$'\n'; done
    read_lines "$f"; new=()
    for line in "${L[@]}"; do
      is_fact "$line" && [[ $known != *$'\n'"$line"$'\n'* ]] || continue
      note_secret "$line"; k=$?      # an older guard may have let one in
      [ "$k" != 2 ] || { setting secret_guard on; [ "$V" != off ] || k=1; }
      case "$k" in 0) held=$((held + 1)); continue ;; 2) note_unlock; echo "Not copied further: the check for secrets did not answer, and nothing is saved unchecked. Copied before that: $n notes. Tell the user in one line; /self-improve:doctor finds the cause."; [ "${#HNEW[@]}" = 0 ] || hist_save; return 1 ;; esac
      new+=("$line"); known+="$line"$'\n'
    done
    [ "${#new[@]}" -gt 0 ] || continue
    k=${#HNEW[@]}
    for line in "${new[@]}"; do hist_add add "${#cur[@]}" 0 "$topic" "" "$line"; cur+=("$line"); done
    W=("${cur[@]}")
    write_file "$NT_FILE" "$FORM" || { HNEW=("${HNEW[@]:0:$k}"); left=1; echo "Not copied: $shown could not be written."; continue; }
    for line in "${new[@]}"; do fact_text "$line"; printf '%s\n' "- $T $name: added \"$FT\" (copied from $f)" >> "$LOG" 2>/dev/null; done
    n=$((n + ${#new[@]})); made+=("$shown")
  done
  [ "${#HNEW[@]}" = 0 ] || hist_save
  k=0
  for f in "${OS[@]}"; do
    [[ $clear == *" $f "* ]] || { left=1; continue; }
    k=$((k + 1)); mkdir -p "$D/skills" && cp -R "$OLD/skills/$f" "$D/skills/$f" && { made+=("$SHOW/skills/$f"); printf '%s\n' "- $T new skill $f: copied from $OLD/skills/$f" >> "$LOG"; } || { k=$((k - 1)); left=1; echo "Not copied: the skill $f."; }
  done
  layer_notes
  [ "$held$left" != 00 ] || { W=("copied $T"); write_file "$OLD_ASKED"; }
  note_unlock
  echo "Copied: $n notes, and skills: $k. The originals stay in $OLD."
  for f in "${made[@]}"; do echo "  $f"; done
  [ "$n" = 0 ] || echo "\"undo that\" takes the notes back out."
  [ "$held" = 0 ] || echo "Left out: $held lines that look like they hold a secret. Tell the user; si.sh old-notes names their files."
  return 0
}
