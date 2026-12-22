# self-improve helper, one part: what the user typed in recent sessions (look-back skill). si.sh loads it and says for which commands.

# ---------- what the user typed in recent sessions ----------
# Claude Code keeps a transcript of every session on this computer, in <home>/.claude/projects/<project>/.
# The look-back skill reads from them what the user typed, to find what the notes missed. This mode
# prints only that: no replies, no tool output, no subagent sessions. Long messages are cut, a long
# run of letters and digits is replaced, and a message the secret guard would refuse is left out.
# Nothing leaves the machine. (A very long line is shortened to its first 4,000 and last 1,500
# characters before bash reads it: the text is at the front, the time and the folder at the back.)
#   si.sh sessions [--days N] [--max CHARS]
junesc() {  # junesc TEXT -> sets U to a JSON string's raw value made readable on one line
  U="$1"
  U="${U//\\n/ }"; U="${U//\\r/}"; U="${U//\\t/ }"; U="${U//\\\"/\"}"; U="${U//\\\\/\\}"
  U="${U#"${U%%[![:space:]]*}"}"
}
prog_of() {  # prog_of COMMAND -> sets P to the program a shell command runs: the first word after cd ... && and VAR=value
  local c="$1" w
  while :; do
    c="${c#"${c%%[![:space:]]*}"}"
    if [[ $c =~ ^cd[[:space:]]+[^\&\;]*(\&\&|\;)(.*)$ ]]; then c="${BASH_REMATCH[2]}"; continue; fi
    if [[ $c =~ ^[A-Za-z_][A-Za-z0-9_]*=[^[:space:]]*[[:space:]]+(.*)$ ]]; then c="${BASH_REMATCH[1]}"; continue; fi
    break
  done
  w="${c%%[[:space:]]*}"; P="${w##*/}"
}
worked_pairs() {  # worked_pairs FILE -> appends to WP lines "date<TAB>repo<TAB>failed<TAB>error<TAB>worked"
  # Claude's own Bash calls in one session, in order. A call that failed (is_error, or "Exit code N") waits for a
  # later call in the same session that runs the same program and worked; that pair is what was worked out. A
  # rerun of the very same command is left out (the fix was elsewhere), and so is a call that never worked again.
  local f="$1" line rest id cmd res err date repo k i
  local Q_ID=() Q_CMD=() F_CMD=() F_ERR=() F_PROG=() F_AGE=()
  local re_use='"type":"tool_use","id":"([^"]+)","name":"Bash","input":\{(.*)$'
  local re_cmd='"command":"(([^"\\]|\\.)*)"'
  local re_res='"tool_use_id":"([^"]+)","type":"tool_result","content":(.*)$'
  local re_str='^"(([^"\\]|\\.)*)"'
  local re_lst='^\[\{"type":"text","text":"(([^"\\]|\\.)*)"'
  date=""; repo=""
  while IFS= read -r line; do
    if [ -z "$date" ]; then INPUT="$line"; jfield timestamp; date="${V:0:10}"; jfield cwd; repo="${V//\\\\//}"; repo="${repo%/}"; fi
    rest="$line"
    while [[ $rest =~ $re_use ]]; do
      id="${BASH_REMATCH[1]}"; rest="${BASH_REMATCH[2]}"
      if [[ $rest =~ $re_cmd ]]; then junesc "${BASH_REMATCH[1]}"; Q_ID+=("$id"); Q_CMD+=("${U:0:200}"); fi
    done
    rest="$line"
    while [[ $rest =~ $re_res ]]; do
      id="${BASH_REMATCH[1]}"; rest="${BASH_REMATCH[2]}"; res=""
      if [[ $rest =~ $re_str ]] || [[ $rest =~ $re_lst ]]; then junesc "${BASH_REMATCH[1]}"; res="$U"; fi
      cmd=""; for (( k = 0; k < ${#Q_ID[@]}; k++ )); do [ "${Q_ID[$k]}" = "$id" ] && { cmd="${Q_CMD[$k]}"; break; }; done
      [ -n "$cmd" ] || continue
      local block="${rest%%\"tool_use_id\"*}" failed=0
      [[ $block == *'"is_error":true'* ]] && failed=1
      [[ $res =~ ^Exit[[:space:]]code[[:space:]][1-9] ]] && failed=1
      prog_of "$cmd"
      if [ "$failed" = 1 ]; then
        err="${res#Exit code [0-9]}"; err="${err#[0-9]}"; err="${err#[0-9]}"; err="${err#"${err%%[![:space:]]*}"}"; err="${err:0:160}"
        F_CMD+=("$cmd"); F_ERR+=("$err"); F_PROG+=("$P"); F_AGE+=(0)
      else
        for (( i = 0; i < ${#F_CMD[@]}; i++ )); do
          [ -n "${F_CMD[$i]}" ] || continue
          F_AGE[$i]=$((F_AGE[$i] + 1))
          if [ "${F_AGE[$i]}" -gt 6 ]; then F_CMD[$i]=""; continue; fi
          [ "$cmd" = "${F_CMD[$i]}" ] && { F_CMD[$i]=""; continue; }
          if [ "$P" = "${F_PROG[$i]}" ] || [[ " $cmd " == *[[:space:]\;\&\|\(/]"${F_PROG[$i]}"[[:space:]]* ]]; then
            WP+=("$date"$'\t'"$repo"$'\t'"${F_CMD[$i]}"$'\t'"${F_ERR[$i]}"$'\t'"$cmd"); F_CMD[$i]=""
          fi
        done
      fi
    done
  done < <(grep -h -e '"name":"Bash"' -e '"type":"tool_result"' -e '"timestamp"' -- "$f" 2>/dev/null | grep -v '"isSidechain":true' | cut_long 20000)
}
cut_long() {  # cut_long HEAD [TAIL]: shortens each long line on stdin to its first HEAD characters, a quote and its last TAIL ones
  case "${OSTYPE:-}" in
    darwin*|*bsd*)   # their sed takes no count above 255
      awk -v h="$1" -v t="${2:-0}" '{ n = length($0); if (n <= h + t) print; else if (t > 0) print substr($0, 1, h) "\"" substr($0, n - t + 1); else print substr($0, 1, h) }' ;;
    *) if [ -n "${2:-}" ]; then sed -E "s/^(.{$1}).{1,}(.{$2})\$/\\1\"\\2/"; else sed -E "s/^(.{$1}).{1,}\$/\\1/"; fi ;;
  esac
}
mode_sessions() {
  local days=7 max=24000 f files line date cutoff text repo sid last="" total=0 n=0 nsess=0 cutnote=0 out=() re tok dig let worked=0 WP=()
  while [ "$#" -gt 0 ]; do
    case "$1" in
      --days) days="${2:-7}"; shift ;;
      --max)  max="${2:-24000}"; shift ;;
      --worked) worked=1 ;;
    esac
    shift
  done
  [[ $days =~ ^[0-9]{1,3}$ ]] || days=7
  [[ $max =~ ^[0-9]{3,6}$ ]] || max=24000
  today; is_date "$T" || return 0
  add_days "$T" "-$days"; cutoff="$OUT"
  load_settings
  [ -d "$D/projects" ] || { echo "No session files found under ~/.claude/projects."; return 0; }
  # oldest session first where find can print the time (GNU find, also in Git Bash); otherwise in the order found
  files="$(find "$D/projects" -mindepth 2 -maxdepth 2 -name '*.jsonl' -mtime "-$((days + 2))" -printf '%T@\t%p\n' 2>/dev/null | sort -n | cut -f2-)"
  [ -n "$files" ] || files="$(find "$D/projects" -mindepth 2 -maxdepth 2 -name '*.jsonl' -mtime "-$((days + 2))" 2>/dev/null)"
  [ -n "$files" ] || { echo "No sessions in the last $days days."; return 0; }
  while IFS= read -r f; do
    [ -f "$f" ] || continue
    while IFS= read -r line; do
      INPUT="$line"
      jfield timestamp; date="${V:0:10}"
      is_date "$date" || continue
      [[ $date < $cutoff ]] && continue
      re='"content"[[:space:]]*:[[:space:]]*"(([^"\\]|\\.)*)"'
      text=""
      if [[ $line =~ $re ]]; then text="${BASH_REMATCH[1]}"; else jfield text; text="$V"; fi
      [ -n "$text" ] || continue
      text="${text//\\n/ }"; text="${text//\\r/}"; text="${text//\\t/ }"; text="${text//\\\"/\"}"; text="${text//\\\\/\\}"
      text="${text#"${text%%[![:space:]]*}"}"
      case "$text" in "<"*|"[Request interrupted"*|"Caveat:"*|"This session is being continued"*|"") continue ;; esac
      if [ "${#text}" -gt 400 ]; then text="${text:0:400} [cut]"; fi
      # a short code given as one ("the support pin is 4471") is too short for any other rule
      shopt -s nocasematch
      if [[ $text =~ (pin|passcode|pass[[:space:]]code|access[[:space:]]code)[[:space:]]*(is|:|=)[[:space:]]*([0-9]{3,10}) ]]; then text="${text//"${BASH_REMATCH[3]}"/[code left out]}"; fi
      shopt -u nocasematch
      # a long run of letters and digits is left out whatever surrounds it: a key pasted without a name gives the guard nothing to go on
      while [[ $text =~ (^|[^A-Za-z0-9+=])([A-Za-z0-9+=]{24,}) ]]; do
        tok="${BASH_REMATCH[2]}"; dig="${tok//[^0-9]/}"; let="${tok//[^A-Za-z]/}"
        if [ "${#dig}" -ge 3 ] && [ "${#let}" -ge 3 ]; then text="${text//"$tok"/[long value left out]}"
        else text="${text//"$tok"/${tok:0:10} ${tok:10}}"; fi      # not a key: break it so the loop moves on
      done
      jfield cwd; repo="${V//\\\\//}"; repo="${repo%/}"
      repo_off "$repo" && continue        # a repo where saving is switched off: what was said there stays there
      repo="${repo##*/}"
      jfield sessionId; sid="$V"
      if [ "$sid|$date" != "$last" ]; then
        last="$sid|$date"; nsess=$((nsess + 1))
        out+=("" "## $date, repo: ${repo:-unknown}")
      fi
      total=$((total + ${#text} + 3))
      out+=("- $text"); n=$((n + 1))
    done < <(grep -h '"type":"user"' -- "$f" 2>/dev/null | grep -v -e '"tool_use_id"' -e '"isSidechain":true' -e '"isMeta":true' -e '"isCompactSummary":true' | cut_long 4000 1500)
  done <<< "$files"
  [ "$n" -gt 0 ] || { echo "No sessions in the last $days days."; return 0; }
  # over the size: the oldest messages go first
  local kept=() i=0
  while [ "$total" -gt "$max" ] && [ "$i" -lt "${#out[@]}" ]; do
    if [[ ${out[$i]} == "- "* ]]; then total=$((total - ${#out[$i]} - 1)); n=$((n - 1)); cutnote=1; out[$i]=$'\x01'; fi
    i=$((i + 1))
  done
  for (( i = 0; i < ${#out[@]}; i++ )); do
    [ "${out[$i]}" = $'\x01' ] && continue
    # a session heading whose messages are all gone goes too
    if [[ ${out[$i]} == "## "* ]]; then
      local j=$((i + 1)) any=0
      while [ "$j" -lt "${#out[@]}" ] && [[ ${out[$j]} != "## "* ]]; do [[ ${out[$j]} == "- "* ]] && any=1; j=$((j + 1)); done
      [ "$any" = 1 ] || { nsess=$((nsess - 1)); [ "${#kept[@]}" -gt 0 ] && [ -z "${kept[${#kept[@]}-1]}" ] && unset "kept[${#kept[@]}-1]"; continue; }
    fi
    kept+=("${out[$i]}")
  done
  out=("${kept[@]}")
  # secrets: one check of everything; only when that finds something, message by message
  local joined
  printf -v joined '%s\n' "${out[@]}"
  if note_secret "$joined"; then
    for (( i = 0; i < ${#out[@]}; i++ )); do
      [[ ${out[$i]} == "- "* ]] || continue
      note_secret "${out[$i]}" && out[$i]="- [a message that looked like it held a secret was left out]"
    done
  fi
  echo "# What the user typed, $cutoff to $T: $n messages in $nsess sessions"
  echo "Only the user's own messages, oldest session first; long ones are cut at 400 characters."
  [ "$cutnote" = 1 ] && echo "The oldest messages were left out to stay near $max characters."
  printf '%s\n' "${out[@]}"
  [ "$worked" = 1 ] || return 0
  # what Claude worked out: a command that failed and a later one of the same program that worked
  while IFS= read -r f; do [ -f "$f" ] && worked_pairs "$f"; done <<< "$files"
  local wout=() wn=0 wlast="" wd wr wf we ww
  for line in "${WP[@]+"${WP[@]}"}"; do
    IFS=$'\t' read -r wd wr wf we ww <<< "$line"
    is_date "$wd" || continue
    [[ $wd < $cutoff ]] && continue
    repo_off "$wr" && continue
    text="failed: \`$wf\` (${we:-no error text}); then worked: \`$ww\`"
    while [[ $text =~ (^|[^A-Za-z0-9+=])([A-Za-z0-9+=]{24,}) ]]; do
      tok="${BASH_REMATCH[2]}"; dig="${tok//[^0-9]/}"; let="${tok//[^A-Za-z]/}"
      if [ "${#dig}" -ge 3 ] && [ "${#let}" -ge 3 ]; then text="${text//"$tok"/[long value left out]}"
      else text="${text//"$tok"/${tok:0:10} ${tok:10}}"; fi
    done
    note_secret "$text" && text="[a command pair that looked like it held a secret was left out]"
    [ "$wd|${wr##*/}" != "$wlast" ] && { wlast="$wd|${wr##*/}"; wout+=("" "## $wd, repo: ${wr##*/}"); }
    wout+=("- $text"); wn=$((wn + 1))
  done
  echo
  if [ "$wn" = 0 ]; then echo "# Commands that failed and then worked: none in these sessions."; return 0; fi
  echo "# Commands that failed and then worked: $wn"
  echo "Claude's own shell commands, read from the tool calls, not the user's words: each failed command with the start of its error, and the later command of the same program that worked in that session."
  printf '%s\n' "${wout[@]}"
  return 0
}
