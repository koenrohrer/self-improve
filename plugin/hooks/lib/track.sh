# self-improve helper, one part: the track record of each note: how often it came up, was corrected and was re-checked. si.sh loads it and says for which commands.

# ---------- the track record ----------
# The prompt hook adds one line to track.new for a request that notes came up for: the day, the topics it was about, and "=" with a note it quoted.
# Everything else happens here, at the end of a turn and when a note is changed, taken back or re-checked: the lines go into track.tsv, one line per
# note with a count: times it came up, last day, corrections, re-checks, last day, the note's words. A note is known by its words, without its
# bracket: a file with another name, a topic that moves out of the session and a new month change nothing, and the same sentence in two places has one
# record. A record goes when its note is in no file and in none of the last 100 changes, so it holds no words the notes and the history do not hold.
topic_hit() {  # is the request (flat2, words between blanks) about the topic kname: it has its name, or two of its telling words (kwords)? The caller has case switched off
  # A word counts with or without a plural s ("postmortem" for the topic postmortems), and once: a keys file written before 0.2.64 may still hold both forms.
  local kw khits=0 kdone=" "
  [[ $flat2 == *" $kname "* || $flat2 == *" ${kname//-/ } "* || $flat2 == *" ${kname}s "* || $flat2 == *" ${kname%s} "* ]] && return 0
  for kw in $kwords; do
    [[ $kdone != *" ${kw%s} "* ]] && [[ $flat2 == *" $kw "* || $flat2 == *" ${kw}s "* || $flat2 == *" ${kw%s} "* ]] && { khits=$((khits + 1)); kdone+="${kw%s} "; }
  done
  [ "$khits" -ge 2 ]
}
track_came() {  # the end of the prompt hook (its variables): write down what this request was about: came, what the hook has named itself, and the loaded topics. No program is started
  read_lines "$SI/track.keys"; [ -n "$flat2" ] || [ "${#L[@]}" = 0 ] || flat_words; shopt -s nocasematch
  kwords=" ${L[*]} "; for kname in $flat2 =; do [ "$kname" = "=" ] && L=(); [[ $kwords == *[$' \t-']"${kname%[sS]}"[$' \ts-']* ]] && break; done        # no word of the request is in the file at all: done
  for kline in "${L[@]}"; do
    kname="${kline%%$'\t'*}"; kwords="${kline#*$'\t'}"
    [[ $kname != */* || $cwd/ == "${kname%CLAUDE.local.md}"* ]] && topic_hit || continue        # notes of one repo count there only
    [[ $kname == */* ]] || [ -f "$RULES/$kname.md" ] && came+=$'\t'"$kname"        # the file asked for last: a look at one is slow on Windows
  done
  shopt -u nocasematch
  [ -n "$came" ] && [ -d "$SI" ] && is_date "$T" && printf '%s\n' "$T$came" >> "$SI/track.new" 2>/dev/null
}
TRACK="$SI/track.tsv"
NOTE_AWK='
function key(l,   r, off, p) {
  sub(/^- /, "", l); r = l; off = p = 0
  while (match(r, /\(20[0-9][0-9]-[0-9][0-9], (told by user|found by Claude)/)) { off += RSTART; p = off; r = substr(r, RSTART + 1) }
  if (p) l = substr(l, 1, p - 1)
  sub(/[ \t]+$/, "", l); return l
}
function fact(l) { return l ~ /^- .*\(.*20[0-9][0-9]-[0-9][0-9].*, (told by user|found by Claude).*\)/ }'
TRACK_AWK='
function know(t) { if (!(t in S)) { S[t] = 1; O[++no] = t } }
function max(a, b) { return a > b ? a : b }
function came(t, day) { if ((t in live) && seen[t] != e) { seen[t] = e; know(t); U[t]++; UL[t] = max(UL[t], day) } }
function times(n) { return n (n == 1 ? " time" : " times") }
{ sub(/\r$/, "") }
k == "rec" && FNR == 1 { since = $3; next }
k == "rec" { a = $1; b = $2; c = $3; d = $4; g = $5; t = $0; for (i = 0; i < 5; i++) sub(/^[^\t]*\t/, "", t); know(t); U[t] = a; UL[t] = b; C[t] = c; R[t] = d; RL[t] = g; next }
k == "new" { ev[++ne] = $0; next }
k == "live" && FNR == 1 { on = top ~ /\// || index($0, "managed by self-improve"); F[++nf] = top }
k == "live" { if (on && fact($0)) { t = key($0); live[t] = 1; i = ++N[top]; at[top, i] = t; raw[top, i] = $0 }; next }
k == "hist" { if ($0 ~ /^[-+]- /) keep[key(substr($0, 2))] = 1; next }
k == "op" { op[++np] = $0 }
END {
  for (e = 1; e <= ne; e++) {
    n = split(ev[e], x, "\t")
    for (i = 2; i <= n; i++) { if (x[i] ~ /^=/) came(substr(x[i], 2), x[1]); else for (j = 1; j <= N[x[i]]; j++) came(at[x[i], j], x[1]) }
  }
  for (i = 1; i <= np; i += 3) {
    a = key(op[i + 1]); b = key(op[i + 2])
    if (op[i] == "tidy") continue
    if (op[i] == "check") { know(a); R[a]++; RL[a] = today; continue }
    know(b)                                           # a correction (1), or one taken back (-1): the record goes on under the new words
    if (a != b && a in S) { U[b] = max(U[b], U[a]); UL[b] = max(UL[b], UL[a]); C[b] = max(C[b], C[a]); R[b] = max(R[b], R[a]); RL[b] = max(RL[b], RL[a]); if (!(a in live)) U[a] = C[a] = R[a] = 0 }
    C[b] = max(C[b] + op[i], 0)
  }
  if (since == "") since = today
  if (show) {
    print "Track record since " since ". Came up: in requests that name the topic or two of its telling words."
    for (i = 1; i <= nf; i++) if (N[F[i]] && (want == "" || want == F[i])) {
      print "\n[" F[i] (F[i] ~ /\// ? "" : ".md") "]"
      for (j = 1; j <= N[F[i]]; j++) {
        t = at[F[i], j]; o = F[i] ~ /^(working-style|conventions|about-me)(-notes)?$/ ? "; holds for every request" : ""
        if (U[t]) o = o "; came up " times(U[t]) ", last " UL[t]
        if (C[t]) o = o "; corrected " times(C[t])
        if (R[t]) o = o "; re-checked " times(R[t]) ", last " RL[t]
        print raw[F[i], j] " [" (o == "" ? "has not come up yet" : substr(o, 3)) "]"
      }
    }
    exit
  }
  print "# since " since
  for (i = 1; i <= no; i++) { t = O[i]; if ((t in live || t in keep) && U[t] + C[t] + R[t] > 0) print U[t] + 0 "\t" UL[t] "\t" C[t] + 0 "\t" R[t] + 0 "\t" RL[t] "\t" t }
}'
track_key() {  # track_key LINE -> TK: the words a note is known by, as key() above has them
  TK="${1#- }"; TK="${TK%(20[0-9][0-9]-[0-9][0-9], told by user*}"; TK="${TK%(20[0-9][0-9]-[0-9][0-9], found by Claude*}"
  TK="${TK%"${TK##*[![:space:]]}"}"
}
track_files() {  # track_files DIR -> TF: every notes file, loaded, waiting or kept in a repo; TA: the same as arguments for awk
  local f d g own=()
  TF=(); TA=(k=live)
  for f in "$RULES"/*.md "$COLD"/*.md; do [ -f "$f" ] && { d="${f##*/}"; TF+=("$f"); TA+=("top=${d%.md}" "$f"); }; done
  while IFS= read -r d; do
    d="${d%$'\r'}"; f="$d/CLAUDE.local.md"
    [ -n "$d" ] && [ -f "$f" ] || continue
    for g in ${own[@]+"${own[@]}"}; do [ "$f" -ef "$g" ] && continue 2; done      # also when one of the two paths goes through a link
    own+=("$f"); TF+=("$f"); TA+=("top=$f" "$f")
  done <<< "$(cat "$SI/repos.list" 2>/dev/null; printf '%s\n' "${1%/}")"
}
track_run() {  # track_run DIR NEW [awk assignments]: the record as it is with the lines of the file NEW counted in; operations come on stdin
  local dir="$1" new="$2" in=(); shift 2
  track_files "$dir"
  [ -f "$TRACK" ] && in+=(k=rec "$TRACK")
  [ -f "$new" ] && in+=(k=new "$new")
  [ -f "$HIST" ] && TA+=(k=hist "$HIST")
  LC_ALL=C awk -F '[\t ]' -v today="$T" "$@" "$NOTE_AWK$TRACK_AWK" "${in[@]}" "${TA[@]}" k=op -
}
track_write() {  # track_write DIR [1|-1|check|tidy OLD NEW]...: count what came up since the last time, then the operations; tidy only lets go of notes that are gone. Nothing to do, nothing started. The caller holds the note lock and has the day in T
  local tmp="$SI/write.tmp.$$.t" new="$SI/track.old" dir="$1"; shift
  [ -s "$SI/track.new" ] || [ "$#" -gt 0 ] || [ ! -f "$TRACK" ] || return 0
  rm -f "$new" 2>/dev/null
  [ -f "$SI/track.new" ] && mv -f "$SI/track.new" "$new" 2>/dev/null      # out of the way first: a request that comes now starts a new file
  if { [ "$#" = 0 ] || printf '%s\n' "$@"; } | track_run "$dir" "$new" > "$tmp" 2>/dev/null && [ -s "$tmp" ] && mv -f "$tmp" "$TRACK" 2>/dev/null; then :
  elif [ -f "$new" ]; then cat "$new" >> "$SI/track.new" 2>/dev/null; fi
  rm -f "$tmp" "$new" 2>/dev/null
  return 0
}
track_keys() {  # the telling words of the topics that ARE loaded, for the prompt hook; those of the others are in $COLD/.keys. Only a file that changed is read again. False when no notes file has changed since the last time
  local out="$SI/track.keys" old=() line f name i again=""
  read_lines "$out"; old=("${L[@]}"); track_files "$1"; W=()
  for (( i = 0; i < ${#TF[@]}; i++ )); do
    f="${TF[$i]}"; name="${f##*/}"; name="${name%.md}"
    case "$f" in "$COLD"/*) newer "$f" "$out" && again=1; continue ;; */CLAUDE.local.md) name="$f" ;; esac
    case "$name" in self-improve-*|working-style|working-style-notes|conventions|conventions-notes|about-me|about-me-notes) continue ;; esac
    if ! newer "$f" "$out"; then for line in "${old[@]}"; do [ "${line%%$'\t'*}" = "$name" ] && { W+=("$line"); continue 2; }; done; fi
    IFS= read -r line < "$f" || true
    [[ $name == */* || $line == *"$MARK"* ]] || continue
    topic_keys "$f" "$name"; again=1
    [ "$NFACTS" -gt 0 ] && W+=("$name"$'\t'"$KEYS")
  done
  [ -z "$again" ] && [ "${W[*]}" = "${old[*]}" ] && return 1
  write_file "$out"          # also with the same words: its date says which files were read
}
mode_track() {  # track [TOPIC|repo] [DIR]: each note as it stands in its file, with its record; reads only
  local want="${1:-}" dir="${2:-$HERE}"
  today; dir="${dir//\\//}"; want="${want%.md}"
  [ "$want" = repo ] && { repo_root "$dir"; want="$R/CLAUDE.local.md"; dir="$R"; }
  track_run "$dir" "$SI/track.new" -v show=1 -v want="$want" < /dev/null
}
mode_checked() {  # checked [DIR]: the notes on stdin, one per line as they stand in their files, were compared with the repo just now and still hold
  local dir="${1:-$HERE}" line f i j give=() ops=() hit=() changed all=$'\n'
  today; is_date "$T" || { echo "Nothing noted: the date could not be read."; return 1; }
  while IFS= read -r line || [ -n "$line" ]; do line="${line%$'\r'}"; track_key "$line"; [ -n "$TK" ] && [[ $all != *$'\n'"$TK"$'\n'* ]] && { give+=("$TK"); all+="$TK"$'\n'; }; done      # a sentence from two files once
  [ "${#give[@]}" -gt 0 ] || { echo "Nothing noted: put the notes that still hold on stdin, one per line."; return 2; }
  note_lock || { echo "Nothing noted: another session is writing notes and did not finish. Try again."; return 1; }
  trap note_unlock EXIT
  repo_root "${dir//\\//}"; track_files "$R"
  for f in "${TF[@]}"; do
    file_form "$f"; read_lines "$f"; W=("${L[@]}"); changed=0
    [[ $f == */CLAUDE.local.md || ${W[0]:-} == *"$MARK"* ]] || continue
    for (( i = 0; i < ${#W[@]}; i++ )); do
      is_fact "${W[$i]}" || continue
      track_key "${W[$i]}"
      for (( j = 0; j < ${#give[@]}; j++ )); do
        [ "$TK" = "${give[$j]}" ] || continue
        [ -n "${hit[$j]:-}" ] || ops+=(check "$TK" "")
        hit[$j]=1; line="${W[$i]#"- $TK"}"                      # the month of a found line says when it was last true; that of a told line when it was told
        [[ $line =~ ^([[:space:]]*\()20[0-9][0-9]-[0-9][0-9](, found by Claude.*)$ ]] && line="- $TK${BASH_REMATCH[1]}${T:0:7}${BASH_REMATCH[2]}" && [ "$line" != "${W[$i]}" ] && { W[$i]="$line"; changed=1; }
        break
      done
    done
    [ "$changed" = 1 ] && write_file "$f" "$FORM"
  done
  track_write "$R" "${ops[@]}"; note_unlock
  echo "Noted as re-checked: $((${#ops[@]} / 3)) of ${#give[@]}."
  for (( j = 0; j < ${#give[@]}; j++ )); do [ -n "${hit[$j]:-}" ] || echo "Not in the notes in these words: ${give[$j]}"; done
}
