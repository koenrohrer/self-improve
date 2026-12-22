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
  if (match(all, / only (for|in|during) /) || match(all, / from /) && !moved(i) && endof(substr(all, RSTART + 6), month[i]) != "" && match(all, / from .* to /)) {
    day = endof(substr(all, RSTART + RLENGTH), month[i]); if (day != "" && day < today && !(yearly && guessed)) { put("over", i, day); return } }
  while (match(s, /(^| )(until|till|through|thru|expires?|expiring|ends?|ending|valid to|runs? to|up to|rest of) /)) {
    s = substr(s, RSTART + RLENGTH); day = endof(s, month[i])
    if (day != "" && day < today && !(yearly && guessed)) { put("over", i, day); return }
  }
}
# a note as words: SUB its words in order, name[] those that are names, paths or codes; VAL what a newer note may give another value: a time, a day, a number, a channel
function take(i,   s, w, n, j, t, l, p, prev, before, gone, was, last) {
  s = " " tolower(text[i]) " "; gsub(/[,.;:!?()]/, " ", s)
  neg[i] = s ~ / (never|not|no|don.?t|doesn.?t|shouldn.?t|mustn.?t|can.?t|cannot|aren.?t|isn.?t|avoid|stop|stopped|without|skip) /
  cue[i] = s ~ / (now|moved|switched|changed|renamed|replace[ds]?|no longer|any ?more|instead|upgraded|archived|retired|left|dropped|migrated|new|stopped|gone|again|from now on|became|raised|lowered|bumped|since|took over|takes over|correction|corrected|cancell?ed|these days|got rid of|scrapped|closed|by now) /
  s = text[i]; gsub(/[^A-Za-z0-9:#@._\/\047<>-]/, " & ", s); n = split(s, w, /[ \t]+/); prev = "."; before = gone = was = last = ""
  for (j = 1; j <= n; j++) {
    t = w[j]; if (t == "") continue
    if (t ~ /^[^A-Za-z0-9#@<]+$/) { if (t !~ /^[(\042`]/) { prev = t; before = gone = "" }; continue }
    p = t ~ /[.:]$/; sub(/[.:\047-]+$/, "", t); l = tolower(t); sub(/^\047/, "", l)
    if (l in num) l = num[l]
    if (l ~ /^[0-9][0-9]?:[0-9][0-9]$/ || l ~ /^[0-9]+(am|pm)$/ || l == "noon" || l == "midnight" || (l ~ /^[0-9]+$/ && tolower(w[j + 1]) ~ /^(am|pm)$/)) value(i, "time", clock(l, tolower(w[j + 1])))
    else if (l ~ /^(mon|tues|wednes|thurs|fri|satur|sun)days?$/) { sub(/s$/, "", l); value(i, "day", l) }
    else if (l ~ /^(hourly|daily|weekly|monthly|quarterly|yearly)$/ && !(tolower(w[j + 1]) ~ /^[a-z]/ && !(tolower(w[j + 1]) in stop))) value(i, "often", l)
    else if (l in mon && l != "may") value(i, "month", mon[l])
    else if (l ~ /^v?[0-9][0-9.,]*(ms|s|m|h|kb|mb|gb|k|th|st|nd|rd|%)?$/) value(i, "num" unit(l " " tolower(w[j + 1])), l)
    else if (l ~ /^#[a-z]/) value(i, "chan", l)
    else if (l ~ /^(gone|archived|retired|deprecated|removed|banned|dead)$/ && was != "" && tolower(w[j + 1]) !~ /^(in|after|to|every|by|at|on)$/) off[i, was] = 1
    else if (l in stop) { if ((l in drops) && !(l == "not" && last == "but") && !(l == "from" && !moved(i))) gone = 1; else if (l !~ /^(the|a|an|to|of|on|in|use|using|for|with|as)$/) gone = ""; if (l !~ /^(the|a|an|our|your)$/) before = "" }
    else {
      l = stem(l)
      if (l in stop) { before = ""; continue }
      word(i, l)
      if (t ~ /^[A-Z]/) { if (prev !~ /^[.:;!?]$/) name[i, l] = 1; else open[i, l] = 1 } else if (l ~ /[a-z0-9][.\/_<][a-z0-9]|[a-z]-[a-z0-9-]*[0-9]/) { name[i, l] = 1; value(i, "path", l) }
      if (before != "") pre[i, l] = before
      if (gone) { off[i, l] = 1; gone = "" }
      before = was = l
    }
    prev = "-"; last = l; if (p) { prev = "."; before = gone = "" }
  }
}
function unit(s) { return s ~ /(ms|[0-9]s|[0-9]h| (second|minute|hour|day|week|month|year)s?)$/ ? "t" : s ~ /[kmgt]b$/ ? "b" : s ~ / (euros?|dollars?|pounds?|eur|usd)$/ ? "m" : s ~ /(%| percent)$/ ? "p" : "" }
function clock(l, half,   h, m) {
  if (l == "noon") return "12:00"; if (l == "midnight") return "0:00"
  if (l ~ /m$/) { half = substr(l, length(l) - 1); l = substr(l, 1, length(l) - 2) }
  h = l + 0; m = l ~ /:/ ? substr(l, index(l, ":") + 1) : "00"; if (half == "pm" && h < 12) h += 12; return h ":" m
}
function value(i, type, v) { if (!((i, type, v) in has)) { has[i, type, v] = 1; VAL[i, ++nv[i]] = type SUBSEP v } }
function word(i, l) { if (!((i, l) in W)) { W[i, l] = ++nw[i]; SUB[i, nw[i]] = l } }
function other(a, b, type, any,   j, x) { for (j = 1; j <= nv[a]; j++) { split(VAL[a, j], x, SUBSEP); if (x[1] == type && (any || !((b, x[1], x[2]) in has))) return 1 }; return 0 }
function sharedvalues(a, b,   j, n) { for (j = 1; j <= nv[a]; j++) if ((b, VAL[a, j]) in has) n++; return n + 0 }
function plain(i, l) { return !((i, l) in name) && !((i, l) in open) }
# what one note is about and the other is not: "payments incidents" and "checkout incidents", staging and prod, over and under
function apart(a, b,   j, l, x, y) {
  for (j = 1; j <= nw[a]; j++) {
    l = SUB[a, j]
    if (((a, l) in pre) && ((b, l) in pre)) { x = pre[a, l]; y = pre[b, l]; if (x != y && !((b, x) in W) && !((a, y) in W) && (((a, x) in name) == ((b, y) in name)) && !(cue[b] && ((a, x) in name))) return 1 }
    else if (!cue[b] && ((b, l) in pre) && !((a, pre[b, l]) in W) && pre[b, l] != "prod" && !((b, pre[b, l]) in name)) return 1           # a narrower thing, not a change: "urgent support tickets"
    if ((l in side) && !((b, l) in W)) for (x = 1; x <= nw[b]; x++) { y = SUB[b, x]; if ((y in side) && side[y] == side[l] && !((a, y) in W)) return 1 }
  }
  x = " " tolower(text[a]) " "; y = " " tolower(text[b]) " "
  return x ~ / (over|above|more than) / && y ~ / (under|below|less than|up to) / || y ~ / (over|above|more than) / && x ~ / (under|below|less than|up to) / || x ~ / during / && y ~ / after / || x ~ / before / && y ~ / after / || x ~ / after / && y ~ / (before|during) /
}
function about(a, b, first,   j, l, seen) {      # is one of the first things a speaks of in b? A name that b does not have may be what changed
  for (j = 1; j <= nw[a] && seen < first; j++) { l = SUB[a, j]; if ((b, l) in W) return 1; if (plain(a, l)) seen++ }
  return 0
}
function against(a, b,   gonename, j, l, sh, na, nb, va, vb, ea, eb, kind) {      # does the newer note b say otherwise than a?
  sh = na = nb = va = vb = 0; ea = eb = kind = ""; gonename = 0
  for (j = 1; j <= nw[a]; j++) { l = SUB[a, j]; if ((b, l) in W) { sh++; na++; if (((b, l) in off) && !((a, l) in off)) { kind = "off"; if ((a, l) in name) gonename = 1 } } else if (!plain(a, l)) va++; else { na++; if ((l in side) && side[l] == 1) ea = l } }
  for (j = 1; j <= nw[b]; j++) { l = SUB[b, j]; if ((a, l) in W) nb++; else if (!plain(b, l)) vb++; else { nb++; if ((l in side) && side[l] == 1 && l != "prod") eb = l } }
  l = sharedvalues(a, b); sh += l; na += l; nb += l
  if (sh < 2 || ea != "" || eb != "" || apart(a, b)) return 0
  if (gonename && where[a] == where[b]) return 1
  if (!about(a, b, 2) || !about(b, a, cue[b] ? 4 : 2)) return 0
  if (kind == "off") return sh >= 0.4 * na
  if (cue[b] && neg[b] && !neg[a] && sh >= 0.6 * na) return 1
  for (j = 1; j <= 11; j++) if (other(a, b, TY[j], moved(b)) && other(b, a, TY[j])) kind = "value"
  if (kind == "value" && (cue[b] ? sh >= 0.5 * na : sh >= 0.55 * na && sh >= 0.5 * nb)) return 1
  if (va && vb && (cue[b] ? sh >= 0.7 * na : sh >= 0.8 * na && sh >= 0.6 * nb)) return 1
  if (neg[a] != neg[b] && sh >= 0.7 * (na + va) && (cue[b] || sh >= 0.6 * (nb + vb))) return 1
  return moved(b) && na > sh && about(a, b, 1) && tolower(text[b]) !~ / (since|because) / && (sh >= 0.6 * na || sh >= 3 && sh >= 0.5 * na)
}
function moved(b,   s) { s = " " tolower(text[b]) " "; gsub(/[,.;:!?()]/, " ", s); return s ~ / (now|moved|switched|changed to|replaced|no longer|any ?more|instead|dropped|from now on|took over|takes over|migrated|correction|cancell?ed|these days|got rid of|scrapped) / }
BEGIN {
  n = split("a an and any all also are as at be been before after below by but can could did do does each else ever every for from get gets go goes going has have he held her here his how if in into is it its just keep keeps kept let like live lives made make makes may me more most must my need needs new newer no nor not now of off old older on once one only or other our out over own per please put puts run runs running said she should so some still such take takes than that the their them then there these they this those through to too two under until up us use used uses using very via want wants was way we were what when where which while who will with within without would you your always never don\047t doesn\047t cannot can\047t again any anymore instead longer since moved move change changed switch switched left dropped stopped stop avoid skip cancelled canceled scrapped correction corrected add adds write written include send sent give given set start starts got come comes thing things day days week weeks am pm first i i\047m i\047ve nothing anything everything something someone everyone place look looks fine enough straight plain same kept sure happen happens higher bigger open opens did doing done", x, " ")
  for (i = 1; i <= n; i++) stop[x[i]] = 1
  n = split("not no instead longer replaces replaced from never without avoid stopped dropped than cancelled canceled scrapped retired archived", x, " "); for (i = 1; i <= n; i++) drops[x[i]] = 1
  n = split("database db production prod configuration config repository repo documentation doc javascript js typescript ts ship releas ships releas shipped releas", x, " "); for (i = 1; i <= n; i += 2) same[x[i]] = x[i + 1]
  n = split("two three four five six seven eight nine ten twelve", x, " "); for (i = 1; i <= n; i++) num[x[i]] = i < 10 ? i + 1 : 12
  n = split("staging prod dev test qa sandbox local demo|frontend backend|internal external|inbound outbound|public private|ios android web mobile|monthly weekly daily quarterly yearly nightly hourly|unit integration", y, "|")
  for (j = 1; j <= n; j++) { m = split(y[j], x, " "); for (i = 1; i <= m; i++) side[x[i]] = side[stem(x[i])] = j }
  n = split("january february march april may june july august september october november december", x, " "); for (i = 1; i <= n; i++) { mon[x[i]] = i; if (x[i] != "may") mon[substr(x[i], 1, 3)] = i }; mon["sept"] = 9
  split("time day often month num numt numb numm nump chan path", TY, " ")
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
  for (a = 1; a <= N; a++) for (b = 1; b <= N; b++) {
    if (a == b || (where[a] ~ /\// || where[b] ~ /\//) && where[a] != where[b]) continue
    if (day[a] > day[b] || length(day[a]) != length(day[b]) && month[a] == month[b] || day[a] == day[b] && (where[a] != where[b] || a > b)) continue
    if (against(a, b)) { put("contradicted", a, raw[b]); break }
  }
  if (since != "" && since <= quarter) for (i = 1; i <= N; i++)
    if (found[i] && month[i] <= half && !hits[text[i]] && !again[text[i]] && !ask[where[i]] && where[i] !~ /\// && where[i] !~ /^(working-style|conventions|about-me)(-notes)?$/) put("unused", i, since)
  for (i = 1; i <= N; i++) if (!(i in said)) print "look\t" i "\t" where[i] "\t" raw[i] "\t" month[i]
}'
mode_stale() {  # stale [DIR]: the notes that may be out of date, numbered, each with what speaks against it; changes nothing
  local dir="${1:-$HERE}" half quarter in=() kind i top line why n=0 out=() all
  today; is_date "$T" || { echo "The date could not be read."; return 1; }
  add_days "$T" -183; half="${OUT:0:7}"; add_days "$T" -90; quarter="$OUT"
  repo_root "${dir//\\//}"; track_files "$R"
  [ -f "$TRACK" ] && in+=(k=rec "$TRACK"); [ -f "$SI/track.new" ] && in+=(k=new "$SI/track.new"); [ -f "$LOG" ] && in+=(k=log "$LOG")
  all="$(LC_ALL=C awk -F '[\t ]' -v today="$T" -v half="$half" -v quarter="$quarter" "$NOTE_AWK$STALE_AWK" "${in[@]}" "${TA[@]}")" || { echo "The notes could not be looked through."; return 1; }
  while IFS=$'\t' read -r kind i top line why; do
    case "$kind" in
      contradicted) why="a newer note says otherwise: ${why#- }" ;;
      over) why="it held until $why" ;;
      unused) why="found by Claude, never re-checked, and no request was about it since $why" ;;
      look) why=""; stale_gone "$top" "$line" ;;
    esac
    [ -n "$why" ] || continue
    [[ $top == */* ]] || top="$top.md"
    n=$((n + 1)); out+=("$n. [$top] $line" "   $why")
  done <<< "$all"
  [ "$n" -gt 0 ] || { echo "No note looks out of date."; return 0; }
  echo "$n of the notes may be out of date. Nothing was changed. Show the user this list and remove only what they name:"
  printf '%s\n' "${out[@]}"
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
    [[ $w =~ ^[A-Za-z_][A-Za-z0-9_-]{3,}$ && ( $w == *[_-]* || $w == *[a-z][A-Z]* ) ]] || continue
    stale_took "(^|[^A-Za-z0-9_])$w([^A-Za-z0-9_]|\$)" . && { why="$w is no longer in $SR_NAME"; break; }
  done
  set +f
}
stale_took() {  # stale_took PATTERN PATHSPEC...: true when the repo's files had the pattern and have it no more
  local re="$1"; shift
  git -C "$SR" grep -qE -e "$re" -- "$@" 2>/dev/null && return 1
  [ -n "$(git -C "$SR" log -1 --since="2 years ago" --format=%h -G"$re" --extended-regexp -- "$@" 2>/dev/null)" ]
}
