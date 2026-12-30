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
  local b=$'\x02'          # a doubled backslash waits as this sign: the n behind it, as in D:\\new, is no line break
  U="${1//\\\\/$b}"; U="${U//\\n/ }"; U="${U//\\r/}"; U="${U//\\t/ }"; U="${U//\\\"/\"}"; U="${U//$b/\\}"
  U="${U#"${U%%[![:space:]]*}"}"
}
worked_pairs() {  # worked_pairs FILE -> prints lines "date<TAB>repo<TAB>failed<TAB>error<TAB>worked"
  # Claude's own Bash calls, in order. A call that failed (is_error, or "Exit code N") waits for one
  # of the next six good calls in the same session that runs the same program; that pair is what was worked out. A
  # rerun of the very same command is left out (the fix was elsewhere), and so is a call that never worked again.
  # awk reads them, since bash took hours for a week of long sessions. It counts bytes, so a cut looks for a whole letter.
  LC_ALL=C grep -h -e '"name":"Bash"' -e '"type":"tool_result"' -e '"timestamp"' -- "$1" 2>/dev/null | LC_ALL=C grep -v '"isSidechain":true' | LC_ALL=C awk '
    function trim(s) { sub(/^[ \t\r\f\v]+/, "", s); return s }
    function first(s, n,   i, k) {      # the first n letters of s
      if (length(s) <= n) return s
      if (substr(s, 1, n) !~ /[\200-\377]/) return substr(s, 1, n)
      for (i = 1; i <= length(s); i++) if (substr(s, i, 1) !~ /[\200-\277]/ && ++k > n) return substr(s, 1, i - 1)
      return s
    }
    function text(s,   i) {      # the JSON string that s starts in, on one line; its first 4,000 bytes are enough
      s = substr(s, 1, 4000); gsub(/\\\\/, "\002", s); gsub(/\\"/, "\003", s)
      if ((i = index(s, "\""))) s = substr(s, 1, i - 1)
      gsub(/\\[nt]/, " ", s); gsub(/\\r/, "", s); gsub(/\t/, " ", s); gsub(/\003/, "\"", s); gsub(/\002/, "\\", s)
      return trim(s)
    }
    function field(name,   i) { i = index($0, "\"" name "\":\""); return i ? text(substr($0, i + length(name) + 4, 4000)) : "" }
    function prog(c) {      # the program that a command runs: the first word after cd ... && and VAR=value
      for (;;) {
        c = trim(c)
        if (match(c, /^cd[ \t\r\f\v]+[^&;]*(&&|;)/) || match(c, /^[A-Za-z_][A-Za-z0-9_]*=[^ ]* +/)) c = substr(c, RLENGTH + 1)
        else break
      }
      sub(/[ \t\r\f\v].*$/, "", c); sub(/^.*\//, "", c); return c
    }
    function runs(c, p,   i) {      # whether p is run anywhere in c
      if (p == "") return 0
      for (c = " " c " "; (i = index(c, p)); c = substr(c, i + 1))
        if (i > 1 && index(" ;&|(/", substr(c, i - 1, 1)) && substr(c, i + length(p), 1) == " ") return 1
      return 0
    }
    function good(c,   i, k, p) {
      p = prog(c); k = 0
      for (i = 1; i <= nf; i++) {
        if (++age[i] > 6 || c == fc[i]) continue
        if (p == fp[i] || runs(c, fp[i])) { print date "\t" repo "\t" fc[i] "\t" fe[i] "\t" c; continue }
        k++; fc[k] = fc[i]; fe[k] = fe[i]; fp[k] = fp[i]; age[k] = age[i]
      }
      nf = k
    }
    date == "" { date = substr(field("timestamp"), 1, 10) }
    repo == "" { repo = field("cwd"); gsub(/\\/, "/", repo); sub(/\/$/, "", repo) }
    index($0, "\"type\":\"tool_result\"") {      # long lines: each is copied and searched as seldom as possible, for the awk of a Mac
      rest = $0
      while ((i = index(rest, "\"tool_use_id\":\""))) {
        rest = substr(rest, i + 15); id = substr(rest, 1, index(substr(rest, 1, 200), "\"") - 1); n = length(id)
        if (!(id in cmd) || cmd[id] == "" || substr(rest, n + 1, 33) != "\",\"type\":\"tool_result\",\"content\":") continue
        rest = substr(rest, n + 34); res = ""
        if (substr(rest, 1, 1) == "\"") res = text(substr(rest, 2, 4000))
        else if (substr(rest, 1, 24) == "[{\"type\":\"text\",\"text\":\"") res = text(substr(rest, 25, 4000))
        bad = res ~ /^Exit code [1-9]/
        if (!bad && (k = index(rest, "\"is_error\":true"))) bad = !(i = index(rest, "\"tool_use_id\"")) || k < i
        if (bad) {
          sub(/^Exit code [0-9]/, "", res); sub(/^[0-9]/, "", res); sub(/^[0-9]/, "", res); res = first(trim(res), 160)
          nf++; fc[nf] = cmd[id]; fe[nf] = res == "" ? "no error text" : res; fp[nf] = prog(cmd[id]); age[nf] = 0
        } else good(cmd[id])
      }
      next
    }
    index($0, "\"name\":\"Bash\"") {
      rest = $0
      while ((i = index(rest, "\"type\":\"tool_use\",\"id\":\""))) {
        rest = substr(rest, i + 24); i = index(rest, "\""); id = substr(rest, 1, i - 1); rest = substr(rest, i)
        if (index(rest, "\",\"name\":\"Bash\",\"input\":{") != 1) continue
        if ((i = index(rest, "\"command\":\"")) && !(id in cmd)) cmd[id] = first(text(substr(rest, i + 11, 4000)), 200)
      }
    }' 2>/dev/null
}
cut_long() {  # cut_long HEAD [TAIL]: shortens each long line on stdin to its first HEAD characters, a quote and its last TAIL ones
  case "${OSTYPE:-}" in
    darwin*|*bsd*)   # their sed takes no count above 255
      awk -v h="$1" -v t="${2:-0}" '{ n = length($0); if (n <= h + t) print; else if (t > 0) print substr($0, 1, h) "\"" substr($0, n - t + 1); else print substr($0, 1, h) }' ;;
    *) if [ -n "${2:-}" ]; then sed -E "s/^(.{$1}).{1,}(.{$2})\$/\\1\"\\2/"; else sed -E "s/^(.{$1}).{1,}\$/\\1/"; fi ;;
  esac
}
mode_sessions() {
  local days=7 max=24000 f files line date cutoff text repo sid last="" total=0 n=0 nsess=0 cutnote=0 out=() re tok dig let worked=0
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
  [ -d "$D/projects" ] || { echo "No session files found under $SHOW/projects."; return 0; }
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
      junesc "$text"; text="$U"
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
  # secrets: each message is judged alone, since one with an open bracket or "request id" in it can hide the next from the guard
  local HIDE=""; [ "${#out[@]}" = 0 ] || guard_each "${out[@]}"
  for (( i = 0; i < ${#out[@]}; i++ )); do
    [[ ${out[$i]} == "- "* && $HIDE == *" $i "* ]] && out[$i]="- [a message that looked like it held a secret was left out]"
  done
  echo "# What the user typed, $cutoff to $T: $n messages in $nsess sessions"
  echo "Only the user's own messages, oldest session first; long ones are cut at 400 characters."
  [ "$cutnote" = 1 ] && echo "The oldest messages were left out to stay near $max characters."
  printf '%s\n' "${out[@]}"
  [ "$worked" = 1 ] || return 0
  # what Claude worked out: a command that failed and a later one of the same program that worked
  # The newest session first, until there are enough pairs or the time is up: a command of Claude's is stopped after two minutes
  local all=() rows=() new=() wout=() wlast="" wd wr wf we ww top=60 unread=0
  while IFS= read -r f; do [ -f "$f" ] && all+=("$f"); done <<< "$files"
  while IFS= read -r f; do
    if [ "${#rows[@]}" -ge "$top" ] || { [ "$SECONDS" -gt 45 ] && [ -n "$wd" ]; }; then unread=$((unread + 1)); continue; fi
    new=(); wd=read
    while IFS= read -r line; do
      IFS=$'\t' read -r wd wr wf <<< "$line"
      is_date "$wd" || continue
      [[ $wd < $cutoff ]] && continue
      repo_off "$wr" || new+=("$line")
    done < <(worked_pairs "$f")
    [ "${#new[@]}" = 0 ] || rows=("${new[@]}" "${rows[@]}")
  done < <([ "${#all[@]}" = 0 ] || ls -t -- "${all[@]}" 2>/dev/null)
  echo
  if [ "${#rows[@]}" = 0 ]; then echo "# Commands that failed and then worked: none in these sessions."; [ "$unread" = 0 ] || echo "The time was up. Not read: the oldest session files, $unread of them."; return 0; fi
  # each line goes through the secret guard alone, which takes a while: only the newest ones are shown
  i=$((${#rows[@]} - top)); [ "$i" -gt 0 ] || i=0
  for (( ; i < ${#rows[@]}; i++ )); do
    IFS=$'\t' read -r wd wr wf we ww <<< "${rows[$i]}"
    text="failed: \`$wf\` ($we); then worked: \`$ww\`"
    while [[ $text =~ (^|[^A-Za-z0-9+=])([A-Za-z0-9+=]{24,}) ]]; do
      tok="${BASH_REMATCH[2]}"; dig="${tok//[^0-9]/}"; let="${tok//[^A-Za-z]/}"
      if [ "${#dig}" -ge 3 ] && [ "${#let}" -ge 3 ]; then text="${text//"$tok"/[long value left out]}"
      else text="${text//"$tok"/${tok:0:10} ${tok:10}}"; fi
    done
    unproven "$text" && text="[a command pair that looked like it held a secret was left out]"
    [ "$wd|${wr##*/}" != "$wlast" ] && { wlast="$wd|${wr##*/}"; wout+=("" "## $wd, repo: ${wr##*/}"); }
    wout+=("- $text")
  done
  if [ "${#rows[@]}" -ge "$top" ]; then echo "# Commands that failed and then worked: the newest $top"; [ "$unread" = 0 ] || echo "Not read: older session files, $unread of them."
  else echo "# Commands that failed and then worked: ${#rows[@]}"; [ "$unread" = 0 ] || echo "The time was up. Not read: the oldest session files, $unread of them."; fi
  echo "Claude's own shell commands, read from the tool calls, not the user's words: each failed command with the start of its error, and the later command of the same program that worked in that session."
  printf '%s\n' "${wout[@]}"
  return 0
}
