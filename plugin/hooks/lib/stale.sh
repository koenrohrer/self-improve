# self-improve helper, one part: saved notes that may have gone stale, for the notes check. si.sh loads it and says for which commands.

# ---------- notes that may be out of date ----------
# Four signs, each with its evidence, and nothing else: a newer note on the same subject says otherwise; the note names something its repo no longer
# has; the note says until when it holds, and that day is over; Claude found it half a year ago and no request has been about it since. It only lists:
# the notes check shows the list and the user decides. It prefers to miss one rather than to doubt a good note.
STALE_AWK='
function put(kind, i, why) { if (!(i in said)) { said[i] = 1; print kind "\t" i "\t" where[i] "\t" raw[i] "\t" why } }
function stem(w) {
  if (w in same) return same[w]
  sub(/\047s$/, "", w)
  if (length(w) > 6 && w ~ /ing$/) w = substr(w, 1, length(w) - 3)
  else if (length(w) > 5 && w ~ /ied$|ies$/) w = substr(w, 1, length(w) - 3) "y"
  else if (length(w) > 4 && w ~ /ed$/) w = substr(w, 1, length(w) - 2)
  else if (length(w) > 4 && w ~ /(s|x|z|ch|sh)es$/) w = substr(w, 1, length(w) - 2)
  else if (length(w) > 3 && w ~ /[^s]s$/) w = substr(w, 1, length(w) - 1)
  if (length(w) > 4 && w ~ /e$/) w = substr(w, 1, length(w) - 1)
  if (length(w) > 4 && w ~ /([bdgklmnprt])$/ && substr(w, length(w), 1) == substr(w, length(w) - 1, 1)) w = substr(w, 1, length(w) - 1)
  return (w in same && w != "ship") ? same[w] : w
}
function lastday(y, m) { return m == 2 ? (y % 4 ? 28 : 29) : (m == 4 || m == 6 || m == 9 || m == 11) ? 30 : 31 }
function ymd(y, m, d) { return sprintf("%04d-%02d-%02d", y, m, d) }
# the day a stretch of words such as "the end of October 2026", "September 12, 2026", "12 Sept" or "Q3 2026" ends, or ""; a missing year is the first one that fits the month the note is from
function endof(s, from,   w, n, i, y, m, d, q) {
  guessed = 0
  if (match(s, /^(the |on |end |of |and |including |friday |monday |tuesday |wednesday |thursday |saturday |sunday )*20[0-9][0-9]-[0-9][0-9](-[0-9][0-9])?/)) {
    s = substr(s, 1, RLENGTH); sub(/^.*[^0-9-]/, "", s); return length(s) == 10 ? s : s "-" lastday(substr(s, 1, 4), substr(s, 6, 2)) }
  n = split(s, w, " "); y = m = d = q = 0
  for (i = 1; i <= n && i <= 8; i++) {
    if (w[i] in mon && !m) m = mon[w[i]]
    else if (w[i] ~ /^20[0-9][0-9]$/ && !y) { y = w[i]; if (m || q) break; m = 12; break }
    else if (w[i] ~ /^[0-9][0-9]?(st|nd|rd|th)?$/ && !d) d = w[i] + 0
    else if (w[i] ~ /^q[1-4]$/) q = substr(w[i], 2) * 3
    else if (w[i] !~ /^(the|end|of|on|and|including|late|early|mid|quarter|month|(mon|tues|wednes|thurs|fri|satur|sun)day)$/) break
  }
  if (q) m = q
  if (!m) return ""
  if (!y) { guessed = 1; y = substr(from, 1, 4); if (m < substr(from, 6, 2) + 0) y++ }
  return ymd(y, m, d ? d : lastday(y, m))
}
function expired(i,   s, day, all, yearly) {
  s = tolower(text[i]); gsub(/[^a-z0-9\047 -]/, " ", s); gsub(/ +/, " ", s); all = " " s " "
  if (all ~ / (was|were|ran|used to|had|lived|worked|stayed|lasted) ([^ ]+ )*(until|till|from) /) return
  yearly = all ~ / (every|each|year|yearly|annual|always|usually|season) /      # "the fiscal year ends on January 31": a day without its year comes back
  if (match(all, / only (for|in|during) /) || match(all, / from /) && all !~ / (moved|changed|switched) / && endof(substr(all, RSTART + 6), month[i]) != "" && match(all, / from .* to /)) {
    day = endof(substr(all, RSTART + RLENGTH), month[i]); if (day != "" && day < today && !(yearly && guessed)) { put("over", i, day); return } }
  while (match(s, /(^| )(until|till|through|thru|expires?|expiring|ends?|ending|valid to|runs? to|up to|rest of) /)) {
    s = substr(s, RSTART + RLENGTH); day = endof(s, month[i])
    if (day != "" && day < today && !(yearly && guessed)) { put("over", i, day); return }
  }
}
# the words of a note, endings cut; how rare a word is in all notes says how much it tells
function take(i,   s, w, n, j, l) {
  s = tolower(text[i] " " (where[i] ~ /\// ? "" : where[i])); gsub(/[^a-z0-9:._\/-]/, " ", s); n = split(s, w, " ")
  for (j = 1; j <= n; j++) {
    l = w[j]; gsub(/^[^a-z0-9]+|[^a-z0-9]+$/, "", l)
    if (l ~ /[a-z]/ && (length(l) < 3 || l in stop)) continue
    if (length(l) > 5) sub(/(ing|ed|es)$/, "", l); if (length(l) > 3 && l !~ /ss$/) sub(/s$/, "", l); if (length(l) > 4) sub(/e$/, "", l)
    if (l != "" && !((i, l) in has)) { has[i, l] = 1; W[i, ++nw[i]] = l; df[l]++ }
  }
}
function near(a, b,   j, l, s) { for (j = 1; j <= nw[a]; j++) { l = W[a, j]; if ((b, l) in has) s += log((N + 1) / df[l]) }; return s * (where[a] == where[b] ? 1.3 : 1) }
BEGIN {
  n = split("the and are for from that this with when then than not only has have was were will its our you your they them their all any into over per can does done who what which where use uses used now never always before after", x, " "); for (i = 1; i <= n; i++) stop[x[i]] = 1
  n = split("january february march april may june july august september october november december", x, " "); for (i = 1; i <= n; i++) { mon[x[i]] = i; if (x[i] != "may") mon[substr(x[i], 1, 3)] = i }; mon["sept"] = 9
}
{ sub(/\r$/, "") }
k == "rec" && FNR == 1 { since = $3; next }
k == "rec" { a = $1; d = $4; t = $0; for (i = 0; i < 5; i++) sub(/^[^\t]*\t/, "", t); hits[t] = a; again[t] = d; next }
k == "new" { m = split($0, x, "\t"); for (i = 2; i <= m; i++) if (x[i] ~ /^=/) hits[substr(x[i], 2)]++; else ask[x[i]]++; next }
k == "log" { if (match($0, /: (added "|replaced ".*" with "- )/)) logged[substr($0, 3, 10) SUBSEP ++nl] = $0; next }
k == "live" && FNR == 1 { on = top ~ /\// || index($0, "managed by self-improve") }
k == "live" && on && fact($0) {
  i = ++N; raw[i] = $0; text[i] = key($0); where[i] = top; month[i] = substr($0, length("- " text[i]) + 1); found[i] = month[i] ~ /found by Claude/
  match(month[i], /20[0-9][0-9]-[0-9][0-9]/); month[i] = substr(month[i], RSTART, 7); take(i)
}
END {
  for (i = 1; i <= N; i++) expired(i)
  for (l in logged) for (i = 1; i <= N; i++) if (index(logged[l], "\"" text[i] "\"") || index(logged[l], "\"- " text[i] " (")) { d = substr(l, 1, 10); if (d > day[i]) day[i] = d }
  for (i = 1; i <= N; i++) if (substr(day[i], 1, 7) != month[i]) day[i] = month[i]
  if (since != "" && since <= quarter) for (i = 1; i <= N; i++)
    if (found[i] && month[i] <= half && !hits[text[i]] && !again[text[i]] && !ask[where[i]] && where[i] !~ /\// && where[i] !~ /^(working-style|conventions|about-me)(-notes)?$/) put("unused", i, since)
  for (i = 1; i <= N; i++) if (!(i in said)) print "look\t" i "\t" where[i] "\t" raw[i] "\t" month[i]
  # for each note the newer ones, two at most, that speak most of the same: the session reads the two and judges, a script cannot
  for (a = 1; a <= N; a++) {
    if (a in said) continue
    top = next_ = 4; to = too = 0
    for (b = 1; b <= N; b++) {
      if (a == b || (where[a] ~ /\// || where[b] ~ /\//) && where[a] != where[b]) continue
      if (day[a] > day[b] || length(day[a]) != length(day[b]) && month[a] == month[b] || day[a] == day[b] && (where[a] != where[b] || a > b)) continue
      s = near(a, b); if (s > top) { next_ = top; too = to; top = s; to = b } else if (s > next_) { next_ = s; too = b }
    }
    if (to) { m = ++np; for (; m > 1 && score[m - 1] < top; m--) { score[m] = score[m - 1]; pair[m] = pair[m - 1] }; score[m] = top; pair[m] = a "\t" where[a] "\t" raw[a] "\t" raw[to] (too && next_ > top / 2 ? "\t" raw[too] : "") }
  }
  for (m = 1; m <= np && m <= 30; m++) print "pair\t" pair[m]
}'
mode_stale() {  # stale [DIR]: the notes that may be out of date, numbered, each with what speaks against it; changes nothing
  local dir="${1:-$HERE}" half quarter in=() kind i top line why n=0 out=() all pairs=()
  today; is_date "$T" || { echo "The date could not be read."; return 1; }
  add_days "$T" -183; half="${OUT:0:7}"; add_days "$T" -90; quarter="$OUT"
  repo_root "${dir//\\//}"; track_files "$R"
  [ -f "$TRACK" ] && in+=(k=rec "$TRACK"); [ -f "$SI/track.new" ] && in+=(k=new "$SI/track.new"); [ -f "$LOG" ] && in+=(k=log "$LOG")
  all="$(LC_ALL=C awk -F '[\t ]' -v today="$T" -v half="$half" -v quarter="$quarter" "$NOTE_AWK$STALE_AWK" "${in[@]}" "${TA[@]}")" || { echo "The notes could not be looked through."; return 1; }
  while IFS=$'\t' read -r kind i top line why; do
    case "$kind" in
      pair) [[ $top == */* ]] || top="$top.md"; pairs+=("[$top] $line" "   newer: ${why//$'\t'/$'\n'   newer: }"); continue ;;
      over) why="it held until $why" ;;
      unused) why="found by Claude, never re-checked, and no request was about it since $why" ;;
      look) why=""; stale_gone "$top" "$line" ;;
    esac
    [ -n "$why" ] || continue
    [[ $top == */* ]] || top="$top.md"
    n=$((n + 1)); out+=("$n. [$top] $line" "   $why")
  done <<< "$all"
  if [ "$n" = 0 ]; then echo "No note has run out, names something that is gone or lies unused."
  else echo "$n of the notes may be out of date. Nothing was changed:"; printf '%s\n' "${out[@]}"; fi
  [ "${#pairs[@]}" = 0 ] || printf '%s\n' "" "Notes that speak of the same things, the older one first. A script cannot tell whether they agree: where the newer one says otherwise about the same thing, the older one is out of date too." "${pairs[@]}"
}
stale_repo() {  # stale_repo DIR: SR_* for one repo: its name, what is in it, what was taken out of it in the last two years
  [ "$SR" = "$1" ] && return 0
  SR="$1"; SR_NAME="${1##*/}"; SR_HAS=""; SR_GONE=""
  git -C "$1" rev-parse -q --verify HEAD >/dev/null 2>&1 || return 0
  SR_HAS=$'\n'"$(git -C "$1" ls-files 2>/dev/null)"$'\n'
  SR_GONE=$'\n'"$(git -C "$1" log --no-renames --diff-filter=D --since="2 years ago" --name-only --format= 2>/dev/null)"$'\n'
}
stale_gone() {  # stale_gone WHERE LINE -> why: something the note names that its repo had and no longer has
  local w said="$2" repo="$R" sure=0 name rest code="" re
  case "$1" in */*) repo="${1%/CLAUDE.local.md}"; sure=1 ;; esac
  stale_repo "$repo"; [ -n "$SR_HAS" ] || return 0
  [[ " ${said//[^A-Za-z0-9_-]/ } " == *" $SR_NAME "* ]] && sure=1
  # words that can be a file, and in backticks also a name in the code
  rest="$said"; while [[ $rest == *'`'*'`'* ]]; do rest="${rest#*\`}"; code+=" ${rest%%\`*} "; rest="${rest#*\`}"; done
  rest="${said//[\`\"\'(),;:<>]/ }"; set -f
  for w in $rest; do
    w="${w#./}"; w="${w%[.!?]}"
    [[ $w == *[./]* && $w == *[A-Za-z]* && $w != /* && $w != *//* && $w != \~* && $w != -* ]] || continue
    [[ $w == */* || $sure = 1 ]] || continue
    w="${w%/}"; [ -e "$repo/$w" ] && continue
    [[ $SR_HAS == *"/$w"$'\n'* || $SR_HAS == *$'\n'"$w"$'\n'* || $SR_HAS == *"/$w/"* || $SR_HAS == *$'\n'"$w/"* ]] && continue
    if [[ $SR_GONE == *$'\n'"$w"$'\n'* || $SR_GONE == *$'\n'"$w/"* || $SR_GONE == *"/$w"$'\n'* ]]; then why="$w is no longer in $SR_NAME"; break; fi
  done
  set +f
  [ -z "$why" ] || return 0
  # a script of package.json, a target of a Makefile or a justfile
  rest="$said "
  re='(npm run|npm run-script|pnpm run|pnpm|yarn run|yarn|bun run|make|just) ([A-Za-z][A-Za-z0-9:_-]*)[^A-Za-z0-9:_-]'
  while [[ $rest =~ $re ]]; do
    name="${BASH_REMATCH[2]}"; w="${BASH_REMATCH[1]} $name"; rest="${rest#*"$w"}"
    case "$w" in
      make*|just*) stale_took "^$name([[:space:]][^=]*)?:" '*akefile' '*.mk' '*justfile' ;;
      *) stale_took "\"$name\"[[:space:]]*:" '*package.json' ;;
    esac && { why="\`$w\` is no longer in $SR_NAME"; return 0; }
  done
  # a name in backticks that the code had
  [ "$sure" = 1 ] || return 0
  set -f
  for w in $code; do
    [[ $w =~ ^[A-Za-z_][A-Za-z0-9_-]{3,}$ && $w =~ [_-]|[a-z][A-Z] ]] || continue        # =~, because in == the bash of a Mac counts capitals into a-z
    stale_took "(^|[^A-Za-z0-9_])$w([^A-Za-z0-9_]|\$)" . && { why="$w is no longer in $SR_NAME"; break; }
  done
  set +f
}
stale_took() {  # stale_took PATTERN PATHSPEC...: true when the repo's files had the pattern and have it no more
  local re="$1"; shift
  git -C "$SR" grep -qE -e "$re" -- "$@" 2>/dev/null && return 1
  [ -n "$(git -C "$SR" log -1 --since="2 years ago" --format=%h -G"$re" --extended-regexp -- "$@" 2>/dev/null)" ]
}
