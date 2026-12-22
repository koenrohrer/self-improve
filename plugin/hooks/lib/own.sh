# self-improve helper, one part: in ask mode, what the user told changes only after their answer. si.sh loads it and says for which commands.

# ---------- the user's own lines in ask mode ----------
# A line marked "told by user" is changed or removed in ask mode only when
#   - the user's latest message itself asks for it ("forget the note about ...", "undo that", a request copied from the notes page), or
#   - the note command names their answer (--answer "yes, do that"): words of their latest message, which is not the first
#     of the session, and the reply before it named the line.
# What the user wrote is read from Claude Code's own record of the session, and nothing of it is kept. Where there is no such record
# (it can be switched off, and other apps have none here) the answer is taken as given.
# A line marked "shared with the team" is not one of them: the user gave it to the team, whose word on it now holds.
own_line() { local re='^- .*\([0-9]{4}-[0-9]{2}, told by user[^)]*\)[[:space:]]*$'; [[ $1 =~ $re && $1 != *", shared with the team)"* ]]; }
own_plain() { printf '%s' "$1" | LC_ALL=C sed 's/\\[nrt]/ /g' | LC_ALL=C tr 'A-Z' 'a-z' | LC_ALL=C tr -d '[:punct:][:space:]'; }      # letters and digits only: a quote may differ in its commas
own_talk() {  # own_talk SESSION -> TK_N messages of the user's, TK_LAST the latest, TK_SAID what was replied between the last two; fails without a record
  local f INPUT V said="" re='"content"[[:space:]]*:[[:space:]]*"(([^"\\]|\\.)*)"'
  TK_N=0; TK_LAST=""; TK_SAID=""
  for f in "$D"/projects/*/"$1".jsonl; do [ -f "$f" ] && break; done
  [ -f "$f" ] || return 1
  while IFS= read -r INPUT; do
    if [[ $INPUT == *'"role":"assistant"'* ]]; then jfield text; said+=" $V"; continue; fi
    if [[ $INPUT =~ $re ]]; then V="${BASH_REMATCH[1]}"; else jfield text; fi
    case "$V" in "<command-"*) ;; ""|"<"*|"[Request interrupted"*|"Caveat:"*|"This session is being continued"*) continue ;; esac
    TK_N=$((TK_N + 1)); TK_LAST="$V"; TK_SAID="$said"; said=""
  done < <(grep -h -e '"type":"user"' -e '"role":"assistant".*"type":"text"' -- "$f" 2>/dev/null | grep -v -e '"tool_use_id"' -e '"isSidechain":true' -e '"isMeta":true' -e '"isCompactSummary":true' | LC_ALL=C cut -c1-20000 | sed 's/$/"/')      # a long one is cut, and closed again
  [ "$TK_N" -gt 0 ]
}
own_request() {  # own_request MESSAGE: does the user themselves ask here for a saved note to be changed, removed or taken back?
  local m="${1:0:400}" r=1
  shopt -s nocasematch
  if [[ $m =~ ^[[:space:]]*(Remove[[:space:]]this[[:space:]]note[[:space:]]from|Change[[:space:]]this[[:space:]]note[[:space:]]in)[[:space:]] \
     || $m =~ ^[[:space:]]*((please|pls|ok|okay|no|actually)[,[:space:]]+)*(undo|take)([[:space:]]+(that|it|this|the[[:space:]]last[[:space:]](one|change|thing)))?([[:space:]]+back)?[[:space:].!]*$ \
     || $m =~ (^|[^a-z])undo[[:space:]].{0,30}(note|change[[:space:]]+[0-9]) \
     || $m =~ (^|[^a-z])(remove|delete|drop|correct|update|change|replace|reword|fix)[[:space:]]+(the|that|this|my|your)[[:space:]]+([^[:space:]]+[[:space:]]+){0,3}note([^a-z]|$) \
     || $m =~ (^|[^a-z])forget[[:space:]]+(that|this|it|about|the|what|my)([^a-z]|$) ]]; then r=0; fi
  [[ $m =~ (not|n.?t|never)[[:space:]]+(remove|delete|drop|correct|update|change|replace|reword|fix|forget|undo) ]] && r=1
  shopt -u nocasematch
  return $r
}
own_asked() {  # own_asked ANSWER SESSION LINE -> true when the user has agreed to a change of LINE; otherwise WHY says what is missing
  local said="${1:-}" k FT KW=() ask='End your reply with a Proposed: line that gives the old text and the new one, say what speaks for it, and wait. After their yes run the note command again with --ok --answer "<their words>".'
  WHY="They have not been asked. $ask"
  if [ -n "${OWN_APP:-}" ] || { [ -n "$2" ] && ! own_talk "$2"; }; then [ -n "$said" ]; return; fi
  [ -n "$2" ] || { WHY="Run it again with --session and the id of this session."; return 1; }
  own_request "$TK_LAST" && return 0
  [ -n "$said" ] && [ "$TK_N" -gt 1 ] || return 1
  said="$(own_plain "$said")"
  [ -n "$said" ] && [[ $(own_plain "$TK_LAST") == *"$said"* ]] || { WHY="--answer has to be words from their latest message. If that message was no answer to this, they have not been asked. $ask"; return 1; }
  fact_text "$3"; told_words "$FT"
  [ "${#KW[@]}" -gt 0 ] || return 0
  shopt -s nocasematch
  for k in "${KW[@]}"; do [[ $TK_SAID == *"$k"* ]] && { shopt -u nocasematch; return 0; }; done
  shopt -u nocasematch
  WHY="Your reply before their latest message did not name this line, so that message was no answer about it. $ask"
  return 1
}

# ---------- PreToolUse, after the secret guard: the same for a file edited by hand ----------
own_has() {  # own_has TEXT LINE: does TEXT, as it stands in JSON, still have LINE's fact, marked as told by the user? The month may differ
  local v FT rest="$1"
  fact_text "$2"; v="$FT"
  [[ $v == *'\'* ]] && jsub '\' '\\'
  [[ $v == *'"'* ]] && jsub '"' '\"'
  [[ $v == *$'\t'* ]] && jsub $'\t' '\t'
  while [[ $rest == *"- $v ("* ]]; do
    rest="${rest#*"- $v ("}"
    [[ $rest == [0-9][0-9][0-9][0-9]-[0-9][0-9]", told by user"* ]] && return 0
  done
  return 1
}
own_shell() {  # own_shell COMMAND NAME: would this command write over, move or remove the notes file NAME? The usual ways only
  local c="${1//\\n/;}" n="$2"
  c="${c//\\\"/\"}"
  [[ $c == *"$n"* ]] || return 1
  [[ $c =~ (^|[^A-Za-z0-9_-])(rm|mv|truncate|unlink|Remove-Item|Move-Item|Clear-Content|Set-Content)[[:space:]][^\;\&\|]*"$n" \
     || $c =~ (sed|perl)([[:space:]].*)?[[:space:]](-[a-zA-Z0-9]*i|--in-place).*"$n" \
     || $c =~ (^|[^>])\>\|?[[:space:]]*[\"\']?[^[:space:]\;\&\|\<\>]*"$n" \
     || $c =~ (^|[^A-Za-z0-9_-])cp[[:space:]][^\;\&\|]*[[:space:]][^[:space:]\;\&\|]*"$n"[\"\']?[[:space:]]*($|[\;\&\|]) \
     || $c =~ (^|[^A-Za-z0-9_-])tee[[:space:]]+[\"\']?[^-[:space:]][^\;\&\|]*"$n" \
     || $c =~ (Set-Content|Out-File[[:space:]]+[^-]|write_text|writeFile|writelines|WriteAll|\.write\(|[\"\']w[b+]?[\"\']) ]]
}
mode_own_edit() {  # the hook's JSON in INPUT: prints a refusal when a line the user told would be lost without their answer
  local tool f files=() line text old new rest sid name lost="" i
  load_settings; setting mode auto; [ "$V" = ask ] || return 0
  jfield session_id; clean_id "$V"; sid="$ID"
  jfield tool_name; tool="$V"
  case "$tool" in
    Bash|PowerShell) hook_dir; repo_root "$DIR"; files=("$RULES"/*.md "$COLD"/*.md "$DIR/CLAUDE.local.md"); [ "$R" -ef "$DIR" ] || files+=("$R/CLAUDE.local.md") ;;
    *) jfield file_path; files=("${V//\\\\//}") ;;
  esac
  for f in "${files[@]}"; do
    name="${f##*/}"
    [ -f "$f" ] || continue
    read_lines "$f"
    [ "$name" = CLAUDE.local.md ] || [[ ${L[0]:-} == *"$MARK"* ]] || continue
    case "$tool" in
      Bash|PowerShell) jfield command; own_shell "$V" "$name" && text="" || continue ;;
      Write) jfield content; text="$V" ;;
      *) # Edit, and MultiEdit with its list: every old text in turn, as the tool will do it
        text=""
        for line in "${L[@]}"; do
          local v="$line"; [[ $v == *'\'* ]] && jsub '\' '\\'; [[ $v == *'"'* ]] && jsub '"' '\"'; [[ $v == *$'\t'* ]] && jsub $'\t' '\t'
          text+="$v\\n"
        done
        rest="$INPUT"; local INPUT="$INPUT"
        while [[ $rest == *'"old_string"'* ]]; do
          rest="${rest#*\"old_string\"}"; [ "$tool" = Edit ] || INPUT="\"old_string\"$rest"
          jfield old_string; old="$V"; jfield new_string; new="$V"
          [ -n "$old" ] && [[ $text == *"$old"* ]] || continue
          if [[ $INPUT =~ \"replace_all\"[[:space:]]*:[[:space:]]*true ]]; then
            line=""; while [[ $text == *"$old"* ]]; do line+="${text%%"$old"*}$new"; text="${text#*"$old"}"; done; text="$line$text"
          else text="${text%%"$old"*}$new${text#*"$old"}"; fi
        done ;;
    esac
    for line in "${L[@]}"; do own_line "$line" && ! own_has "$text" "$line" && { lost="$line"; break; }; done
    [ -n "$lost" ] && break
  done
  [ -n "$lost" ] || return 0
  [ -n "$sid" ] && own_talk "$sid" && own_request "$TK_LAST" && return 0
  fact_text "$lost"
  jstr "self-improve: not written. Ask mode is on, and the user told you this line of $name, which would be changed or lost: \"$FT\". It changes only after their answer. If they have not been asked, end your reply with a Proposed: line that gives the old text and the new one, and wait. If they have agreed, use the note command of the capture-knowledge skill with --replace or --remove, --ok and --answer \"<their words>\". Other lines of the file can still be edited."
  printf '{"hookSpecificOutput":{"hookEventName":"PreToolUse","permissionDecision":"deny","permissionDecisionReason":%s}}\n' "$J"
}
