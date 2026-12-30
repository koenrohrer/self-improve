# self-improve helper, one part: during and after a turn: a failed command, a compaction, the page kept up to date. si.sh loads it and says for which commands.

ACK='^[[:space:]]*(got[[:space:]]it|understood|noted|will[[:space:]]do|good[[:space:]]to[[:space:]]know|makes[[:space:]]sense|ok(ay)?,?[[:space:]]+(got[[:space:]]it|noted|understood)|thanks,?[[:space:]]+(noted|got[[:space:]]it))([^a-z]|$)'
GOTCHA='(fail(s|ed)?|error(s|ed)?|breaks?|broke)[^.]{0,40}[[:space:]](until|unless|without)[[:space:]]|(writes?|wrote|does|did|prints?|printed|creates?|created)[[:space:]](nothing|no[[:space:]]file)|silently|exit(s|ed)?[[:space:]](code[[:space:]])?0[,[:space:]]+(but|and|yet)|only[[:space:]](works?|writes?|runs?)[[:space:]](if|when|after|once)|(has|have|had|needs?|needed)[[:space:]]to[[:space:]](be[[:space:]])?(run|set|exist|created?|generated?|built)[[:space:]a-z]{0,20}(first|before)|(is|was)[[:space:]]broken|not[[:space:]]documented|undocumented|(off|disabled|turned[[:space:]]off)[[:space:]]by[[:space:]]default|(rather[[:space:]]than|instead[[:space:]]of|not)[[:space:]](from[[:space:]])?(the|a|its)[[:space:]]cache|(answers?|answered|reads?|serves?|served|came|comes)[[:space:]]from[[:space:]](the|a|its)[[:space:]]cache|cached[[:space:]](copy|results?|output|data|answer|numbers|figures)'
# "defaults to the dev split ... which does not match the table": a default that explains a mismatch, on one line
GOTCHA+='|(defaults?[[:space:]]to|by[[:space:]]default)[^'$'\n'']{0,200}(does[[:space:]]not|doesn.?t|do[[:space:]]not|don.?t|did[[:space:]]not|didn.?t)[[:space:]]match'
FAIL_NOTE='self-improve: a command has failed in this turn. If you find out what works and it is not obvious (the right command or flag, a variable that has to be set, a step that has to come first, a file that has to exist), that is a worked-out fact: after the task, save it with the capture-knowledge skill as a found-by-Claude line with the command that proves it, and end with the Saved: or Proposed: line. If the failures were ordinary (a typo, a test that failed and you fixed the code, a search with no match), save nothing and do not mention this.'
mode_tool_failed() {
  read_input
  [[ $INPUT == *'"agent_id"'* ]] && return 0                      # inside a subagent: its turn is not the user's
  [[ $INPUT =~ \"is_interrupt\"[[:space:]]*:[[:space:]]*true ]] && return 0
  local sid err f said=""
  jfield session_id; clean_id "$V"; sid="$ID"
  [ -n "$sid" ] || return 0
  jfield error; err="$V"
  # "Exit code 1" and nothing else is a search without a match or a check that says no, not a wrong attempt
  [[ -z $err || $err =~ ^Exit\ code\ [0-9]+(\\n|[[:space:]])*$ ]] && return 0
  f="$SI/fails/$sid"
  [ -d "$SI/fails" ] || mkdir -p "$SI/fails" 2>/dev/null
  [ -s "$f" ] && said=1
  printf '1\n' > "$f" 2>/dev/null                                 # each time: its date is compared with the change log's
  [ -z "$said" ] || return 0                                      # once per turn
  paused "$sid" && return 0
  hook_dir; repo_off "$DIR" && return 0
  load_settings; setting found_nudge on; [ "$V" = off ] && return 0
  jstr "$FAIL_NOTE"
  printf '{"hookSpecificOutput":{"hookEventName":"PostToolUseFailure","additionalContext":%s}}\n' "$J"
}
# Before the conversation is compacted: what the summary has to keep, so that nothing learned is lost with the
# old messages. The hook's output is used as instructions for the summary.
mode_pre_compact() {
  printf '%s\n' 'Keep these in the summary, in the words used, whenever the conversation holds them: (1) anything the user said about how they or their company do things (a rule, a convention, a correction of how you worked), and whether a "Saved:" line confirmed that it was written to notes; (2) any "Proposed:" line the user has not answered yet; (3) a command, a variable or an order of steps that turned out to be the right way after an attempt failed, and whether it was saved; (4) whether the user paused saving for this session or switched it off for this repo.'
}
follow_model() {
  # Which model wrote the reply that just ended? The transcript names it, so a switch with /model is
  # noticed here, one reply later, without a hook event of its own (PostModelSwitch exists only since
  # Claude Code 2.1.251, and a plugin that names an event the running version does not know fails to load).
  local tp buf name
  jfield session_id; clean_id "$V"
  [ -n "$ID" ] && [ -d "$SI" ] || return 0
  jfield transcript_path; tp="${V//\\//}"
  [ -n "$tp" ] && [ -f "$tp" ] || return 0
  buf="$(tail -c 32000 "$tp" 2>/dev/null)" || return 0
  [[ $buf == *'"model":"'* ]] || return 0
  name="${buf##*\"model\":\"}"; name="${name%%\"*}"
  [ -n "$name" ] && [[ $name != \<* ]] || return 0
  small_model "$ID" "$name"
}
found_fix() {  # found_fix RECORD: the programs that failed behind `; echo "exit $?"` and then worked with a flag or a variable more, in the turn that just ended, one per line. The shell of such a command ends well, so the hook for failed commands is not called. Read from Claude Code's own record: nothing runs after each command for it
  # The n-th `$?` of a command belongs to the n-th such line of its output; with another number of lines nothing is said. A file changed in between was the fix, so what failed before it is forgotten. Only names come out, never a command: it may hold a secret
  tail -c 400000 "$1" 2>/dev/null | LC_ALL=C awk '
    function name(c,   n, w, i, p) {      # the program of a command and its extras: flags and variables, in X
      n = split(c, w, /[ \t]+/); p = ""; X = " "
      for (i = 1; i <= n; i++) {
        if (w[i] == "") continue
        if (w[i] ~ /^-/ || (p == "" && w[i] ~ /^[A-Za-z_][A-Za-z0-9_]*=/)) { if (p == "" && w[i] ~ /^-[ce]$/) return ""; X = X w[i] " "; if (p != "") q = 1; continue }
        if (p == "" && w[i] ~ /^([^ ]*\/)?(python[0-9.]*|node|bash|sh|ruby|perl|npx|env|sudo|time|uv|poetry|run|export)$/) continue
        if (p == "") { p = w[i]; sub(/^.*\//, "", p); if (p ~ /^(cat|ls|grep|rg|cd|head|tail|find|sed|awk|test|rm|cp|mv|mkdir|echo|printf|diff|which|wc|sort|true|false|curl)$/ || p !~ /^[A-Za-z0-9_.-]+$/ || length(p) > 60) return ""; if (p ~ /\./) q = 1; else q = 0; continue }
        if (!q && w[i] ~ /^[a-z][a-z:-]*$/ && length(w[i]) < 30) p = p " " w[i]
        q = 1
      }
      return p
    }
    function more_of(old, now, p,   n, w, i, got) {      # a flag or variable came in and none went out: a swapped one is mostly a typing error. A test that passes with one flag more was mostly repaired
      n = split(old, w, " "); for (i = 1; i <= n; i++) if (!index(now, " " w[i] " ")) return 0
      n = split(now, w, " "); for (i = 1; i <= n; i++) if (!index(old, " " w[i] " ") && (w[i] !~ /^-/ || p !~ /test|lint/)) got = 1
      return got
    }
    !/"isSidechain":false/ || substr($0, 1, 13) == "{\"type\":\"api-" { next }
    /"type":"user"/ && !/"type":"tool_result"/ { if ($0 !~ /"isMeta":true/) hits = ""; next }
    /"type":"tool_use"/ && (/"name":"(Edit|Write|MultiEdit|NotebookEdit)"/ || (/"name":"Bash"/ && /sed -i|git (apply|checkout|stash|pull|merge)|\.write|>[ ]*[^ ;&|<]*\.(py|jsx?|tsx?|go|rs|java|rb|sh|c|h|cpp|kt|php|cs)[ ;\\"]/)) { split("", open) }
    /"type":"tool_use"/ && /"name":"Bash"/ && /\$\?/ && !/hooks\/si\.sh/ {
      match($0, /"type":"tool_use","id":"[^"]*"/); id = substr($0, RSTART + 24, RLENGTH - 25)
      c = $0; sub(/.*"command":"/, "", c); gsub(/\\"/, "\001", c); sub(/".*/, "", c); gsub(/\\n/, ";", c); gsub(/\001/, "\"", c)
      asked[id] = split(c, part, /\$\?/) - 1
      for (i = 1; i <= asked[id]; i++) { c = part[i]; if (i > 1) sub(/^[^;]*;/, "", c); if (!sub(/[ \t]*;[^;]*$/, "", c)) c = ""; sub(/^.*(;|&&|\|)[ \t]*/, "", c); cmd[id, i] = c }
      next }
    /"type":"tool_result"/ { match($0, /"tool_use_id":"[^"]*"/); id = substr($0, RSTART + 15, RLENGTH - 16); if (!(id in asked)) next
      t = $0; sub(/.*"type":"tool_result","content":"/, "", t); if (t !~ /","is_error":false/) next
      sub(/","is_error":false.*/, "", t); k = split(t, line, /\\n/); n = more = 0
      for (i = 1; i <= k; i++) if (tolower(line[i]) ~ /^[^0-9"\\]*(exit|rc|status|code)[a-z]*[ =:]*[0-9]+[^a-z0-9]*$/) { n++; bad[n] = line[i] ~ /[ =:][1-9][0-9]*[^0-9]*$/ ? 1 + more : 0; more = 0 } else if (line[i] ~ /[^ =-]/) more = 1
      if (n != asked[id]) next
      for (i = 1; i <= n; i++) { if ((p = name(cmd[id, i])) == "") continue
        if (bad[i] == 2) { if (!(p in open)) open[p] = X }
        else if (!bad[i] && p in open) { if (more_of(open[p], X, p)) hits = hits p "\n"; delete open[p] } } }
    END { printf "%s", hits }'
}
mode_page_refresh() {
  read_input
  [[ $INPUT == *'"agent_id"'* ]] && return 0
  follow_model
  hook_dir
  # what came up in this turn goes into the track record now, before a file can be renamed or edited by hand
  # and what the plugin keeps of a note besides its file (words, records, told lines) follows a note that was changed by hand: it may have held a secret
  local tidy=() all="" ends=1 W L
  ( track_keys "$DIR" ) && all=1                         # for the next request; not when a note is saved, where others wait for the lock
  [ -f "$SI/track.tsv" ] && newer "$HIST" "$SI/track.tsv" && all=1
  [ -z "$all" ] && ! repo_moved "$DIR" || tidy=(tidy "" "")
  if [ -s "$SI/track.new" ] || [ "${#tidy[@]}" -gt 0 ]; then
    today
    trap 'note_unlock; exit 0' EXIT      # `claude -p` ends this hook as soon as it is done itself: the lock goes with it. note_unlock gives back only a lock this program has taken
    if note_lock 5; then [ -z "$all" ] || { [ ! -d "$COLD" ] || write_index; related_notes; }; track_write "$DIR" "${tidy[@]}"; note_unlock
    elif [ -n "$all" ]; then keys_old; fi                  # another session is writing: the next turn does this
  fi
  told_follow
  refresh_page "$DIR"
  # the reply of the turn that just ended: a gotcha described and nothing saved is flagged for the next prompt
  local msg
  jfield last_assistant_message; msg="$V"
  jfield session_id; clean_id "$V"
  [ -n "$ID" ] && [ -n "$msg" ] || return 0
  local said="" tp fix names="" told=""; tp="$(jfield transcript_path; printf '%s' "${V//\\//}")"
  [[ $msg =~ (Saved|Proposed|Not\ saved): ]] && told="${msg#*"${BASH_REMATCH[0]}"}"
  [ -z "$tp" ] || [ ! -f "$tp" ] || while IFS= read -r fix; do [[ $told == *"$fix"* || ", $names," == *", $fix,"* ]] || names+="${names:+, }$fix"; done < <(found_fix "$tp")
  if [ -n "$names" ]; then said="3 $names"; elif [ -n "$told" ]; then return 0; fi
  shopt -s nocasematch
  if [ -n "$said" ]; then :
  elif [[ $msg =~ $GOTCHA ]]; then said=1
  elif [[ $msg =~ $ACK ]] && [ "${#msg}" -le 600 ]; then said=2; fi      # "Got it." and nothing else: the user told Claude something and it was not saved
  shopt -u nocasematch
  [ -n "$said" ] || return 0
  paused "$ID" && return 0
  load_settings; repo_off "$DIR" && return 0
  [ -d "$SI/fails" ] || mkdir -p "$SI/fails" 2>/dev/null
  printf '%s\n' "$said" > "$SI/fails/$ID.said" 2>/dev/null
  return 0
}
