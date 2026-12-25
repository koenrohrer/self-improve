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
  local sid err f n=0
  jfield session_id; clean_id "$V"; sid="$ID"
  [ -n "$sid" ] || return 0
  jfield error; err="$V"
  # "Exit code 1" and nothing else is a search without a match or a check that says no, not a wrong attempt
  [[ -z $err || $err =~ ^Exit\ code\ [0-9]+(\\n|[[:space:]])*$ ]] && return 0
  f="$SI/fails/$sid"
  [ -d "$SI/fails" ] || mkdir -p "$SI/fails" 2>/dev/null
  [ -s "$f" ] && { IFS= read -r n < "$f" || true; }
  [[ $n =~ ^[0-9]+$ ]] || n=0
  n=$((n + 1)); printf '%s\n' "$n" > "$f" 2>/dev/null
  [ "$n" = 1 ] || return 0                                        # once per turn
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
  shopt -s nocasematch
  if [[ $name == *haiku* ]]; then mkdir -p "$SI/sessions" 2>/dev/null && : > "$SI/sessions/$ID.small" 2>/dev/null
  else rm -f "$SI/sessions/$ID.small" 2>/dev/null; fi
  shopt -u nocasematch
  return 0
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
  [[ $msg == *"Saved:"* || $msg == *"Proposed:"* || $msg == *"Not saved:"* ]] && return 0
  shopt -s nocasematch
  if [[ $msg =~ $GOTCHA ]]; then
    shopt -u nocasematch
    paused "$ID" && return 0
    load_settings; repo_off "$DIR" && return 0
    [ -d "$SI/fails" ] || mkdir -p "$SI/fails" 2>/dev/null
    printf '1\n' > "$SI/fails/$ID.said" 2>/dev/null
  elif [[ $msg =~ $ACK ]] && [ "${#msg}" -le 600 ]; then
    # "Got it." and nothing else: the user told Claude something and it was not saved
    shopt -u nocasematch
    paused "$ID" && return 0
    load_settings; repo_off "$DIR" && return 0
    [ -d "$SI/fails" ] || mkdir -p "$SI/fails" 2>/dev/null
    printf '2\n' > "$SI/fails/$ID.said" 2>/dev/null
  fi
  shopt -u nocasematch
  return 0
}
