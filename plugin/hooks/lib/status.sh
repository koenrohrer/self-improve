# self-improve helper, one part: the one-screen status of the home skill. si.sh loads it and says for which commands.

# ---------- status (home skill) ----------
mode_status() {
  local sid="" dir="${2:-$HERE}" version="" saving="on" mode cap line f facts=0 files=0 skills=0 n cold=0
  clean_id "${1:-}"; sid="$ID"
  today; load_settings; load_state
  read_lines "$ROOT/.claude-plugin/plugin.json"
  for line in "${L[@]}"; do [[ $line =~ \"version\"[[:space:]]*:[[:space:]]*\"([^\"]+)\" ]] && version=" ${BASH_REMATCH[1]}"; done
  setting mode auto; mode="$V"
  setting cap 30; cap="$V"
  if paused "$sid"; then saving="paused for this session"
  elif repo_off "$dir"; then saving="off in this repo"; fi
  printf 'self-improve%s | mode: %s | saving: %s\n' "$version" "$mode" "$saving"

  for f in "$RULES"/*.md "$COLD"/*.md; do
    [ -f "$f" ] || continue
    read_lines "$f"
    [[ ${L[0]:-} == *"$MARK"* ]] || continue
    files=$((files + 1)); [[ $f == "$COLD"/* ]] && cold=$((cold + 1))
    for line in "${L[@]}"; do [[ $line == "- "*[![:space:]]* ]] && facts=$((facts + 1)); done
  done
  for f in "$D"/skills/*/SKILL.md; do
    [ -f "$f" ] || continue
    [ -d "${f%/SKILL.md}/.claude-plugin" ] && continue
    skills=$((skills + 1))
  done
  local here=0 herenote=""
  if [ -f "${dir%/}/CLAUDE.local.md" ]; then
    read_lines "${dir%/}/CLAUDE.local.md"
    for line in "${L[@]}"; do is_fact "$line" && here=$((here + 1)); done
    [ "$here" -gt 0 ] && herenote=" | this repo only: $here"
  fi
  local own=""
  own_memory "$dir" ""
  if [ "$AM" = on ] && { [ "$AM_N" -gt 0 ] || [ "$AM_WATCHED" = no ]; }; then
    own=" | Claude Code's own memory: $AM_N entr$([ "$AM_N" = 1 ] && echo y || echo ies) here"
    [ "$AM_WATCHED" = no ] && own="$own (custom folder, not watched by the secret guard)"
  fi
  if [ "$facts" = 0 ]; then printf 'Notes: none yet%s | personal skills: %s%s\n' "$herenote" "$skills" "$own"
  else printf 'Notes: %s in %s file%s (cap %s per file%s)%s | personal skills: %s%s\n' "$facts" "$files" "$([ "$files" = 1 ] || echo s)" "$cap" "$([ "$cold" = 0 ] || echo ", $cold loaded only when needed")" "$herenote" "$skills" "$own"; fi
  local made="" more=0 i      # the skills it made that are still there, the newest first
  read_lines "$LOG"
  for (( i = ${#L[@]} - 1; i >= 0; i-- )); do
    [[ ${L[$i]} =~ ^-\ [0-9-]+\ new\ skill\ ([a-z0-9-]+) ]] && f="${BASH_REMATCH[1]}" && [ -f "$D/skills/$f/SKILL.md" ] || continue
    [[ ", $made, " == *", $f, "* ]] && continue
    if [ "${#made}" -lt 80 ]; then made+="${made:+, }$f"; else more=$((more + 1)); fi
  done
  [ -z "$made" ] || printf 'Skills it made: %s%s\n' "$made" "$([ "$more" = 0 ] || echo " and $more more")"
  if [ -f "$SI/repos.list" ]; then
    local other="" r n2
    read_lines "$SI/repos.list"
    local repos=("${L[@]}")
    for r in "${repos[@]}"; do
      [ "$r" = "${dir%/}" ] && continue
      [ -f "$r/CLAUDE.local.md" ] || continue
      read_lines "$r/CLAUDE.local.md"; n2=0
      for line in "${L[@]}"; do is_fact "$line" && n2=$((n2 + 1)); done
      [ "$n2" -gt 0 ] && other+="${other:+, }${r##*/} ($n2)"
    done
    [ -n "$other" ] && printf 'Notes kept in other repos: %s\n' "$other"
  fi

  local c g
  state_get cleanup_due; c="${V:-not set}"
  state_get digest_due; g="${V:-not set}"
  setting digest on; [ "$V" = off ] && g="off"
  printf 'Next notes check: %s | next weekly look back: %s\n' "$c" "$g"

  if [ "${#ONCE[@]}" -gt 0 ]; then
    printf 'Waiting: %s workflow%s done once, a skill the next time you ask\n' "${#ONCE[@]}" "$([ "${#ONCE[@]}" = 1 ] || echo s)"
  else
    printf 'Waiting: nothing\n'
  fi

  local offs=""
  for line in "${SET[@]}"; do [[ $line =~ $NO_SAVE ]] && offs+="${offs:+, }${BASH_REMATCH[1]}"; done
  [ -n "$offs" ] && printf 'Saving is off in: %s\n' "$offs"

  read_lines "$LOG"
  local saves=()
  for line in "${L[@]}"; do   # a logged proposal or open question is not a save
    V="${line%%\"*}${line##*\"}"      # the words of a note do not count
    [[ $line == "- "* && $V != *"(not applied"* && $V != *"(unanswered"* && $V != *": asked about "* && $V != *": proposed "* ]] && saves+=("$line")
  done
  n=${#saves[@]}
  if [ "$n" = 0 ]; then printf 'Last saves: none yet\n'
  else
    printf 'Last saves:\n'
    local start=$(( n > 3 ? n - 3 : 0 ))
    for (( i = n - 1; i >= start; i-- )); do
      line="${saves[$i]}"
      [ "${#line}" -gt 110 ] && line="${line:0:107}..."
      printf '%s\n' "$line"
    done
  fi
  local other=ask; [ "$mode" = ask ] && other=auto
  printf 'You can say: "what have you saved" | "what did you learn this week" | "clean up my notes" | "don'"'"'t save anything this session" | "switch to %s mode"\n' "$other"
  printf '%s\n' 'Check the install: /self-improve:doctor'
}
