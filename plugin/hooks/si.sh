#!/usr/bin/env bash
# self-improve helper: the plugin's deterministic bookkeeping, so Claude does not have to do it.
#
#   si.sh session-start          SessionStart hook (JSON on stdin): first-run welcome, state file, upkeep
#   si.sh rules                  the other SessionStart hook: the standing rules, the short ones or the long ones
#   si.sh subagent               SubagentStart hook (JSON on stdin): the line that sends a subagent to the notes
#   si.sh prompt                 UserPromptSubmit hook (JSON on stdin): a reminder, only when the request calls for one
#   si.sh page-refresh          Stop hook (JSON on stdin): rebuild the notes page when what it shows has changed
#   si.sh tool-failed            PostToolUseFailure hook (JSON on stdin): the first failed command of a turn, with a reminder
#   si.sh pre-compact            PreCompact hook: what the summary has to keep
#   si.sh page [--open] [dir]    build the notes page now (notes-page skill)
#   si.sh page-edit              apply the edits from the notes page that the prompt hook had no time for
#   si.sh try-skill NAME ...    run a drafted skill's steps once in a throwaway copy, then keep it
#   si.sh status [session] [dir] one-screen status for the home skill
#   si.sh pause|resume <session> pause or resume saving for one session
#   si.sh repo-off|repo-on [dir] switch saving off or on for one repo
#   si.sh repo-notes [dir]       say whether CLAUDE.local.md may be written in this repo, and make git ignore it
#   si.sh own-memory [dir]       where Claude Code's own memory of this repo is, and whether it is on
#   si.sh note <topic|repo> ...  save, reword or remove a note, the facts on stdin (capture-knowledge skill); history [N] lists the changes, undo [ID] takes one back
#   si.sh agents on|save|off <app>   give new sessions of another app (lib/apps/) the saved notes, read only or with saving (settings skill); agents status
#   si.sh agent-start <app>        that app's session start hook (JSON on stdin): the notes, in the app's own format
#   si.sh agent-save <app> <topic> [--replace PART | --remove PART] [--ok]   a save from there, the fact on stdin
#   si.sh track [topic|repo] [dir]   each note with its track record: how often it came up, was corrected and re-checked (notes-show skill)
#   si.sh checked [dir]          the notes on stdin were just compared with the repo and still hold (notes-cleanup skill)
#   si.sh own-edit               called by the secret guard in ask mode (hook JSON on stdin): refuses an edit that would lose a line the user told
#   si.sh related                the notes that are not loaded and have no example requests beside them yet (notes-cleanup skill)
#   si.sh sync on <folder>|off|status|now|keep   the same notes on more than one computer, through a folder the user names (settings skill)
#   si.sh stale [dir]            the notes that may be out of date, each with what speaks against it (notes-cleanup skill)
#   si.sh told [dir]             for each "told by user" line, the lines of this repo that use the same words (notes-cleanup skill)
#   si.sh sessions [--days N]    what the user typed in recent sessions (look-back skill)
#   si.sh import [save ...]      what CLAUDE.md and the rule files of other tools already say, as a numbered list; saves the chosen numbers (learn-repo skill)
#   si.sh team-update            bring the team's shared notes up to date now (settings skill); with company_update on, every session start does it in the background
#   si.sh team-news <session>    what the team changed in its shared notes while this session was open; the prompt hook calls it
#   si.sh old-notes [copy|leave]   notes that lie in ~/.claude although CLAUDE_CONFIG_DIR names another folder: what is there, copy them, or do not ask again
#   si.sh --self-test            check the helpers
#   si.sh --speed                time one prompt hook call on this machine
#
# The hook modes always exit 0, print only text meant for Claude, and never block anything.
# This file has what several commands share, and the list of commands at its end; each command's own part is in lib/, and only what a command needs is read.
# Needs bash only (Git Bash on Windows); starts no other program on an ordinary prompt.
CR_CHECK=
[ -z "$CR_CHECK" ] || { echo "si.sh: this script has Windows line endings and is not running" >&2; exit 3; } # keep this comment: it absorbs the stray CR

# Claude Code keeps ~/.claude under %USERPROFILE% on Windows; Git Bash's HOME can point elsewhere (a network share).
HERE="$PWD"               # the current folder the way Claude Code writes it: Git Bash says /c/Users or /tmp, the hooks are given C:/Users
case "${SELF_IMPROVE_OS:-${OSTYPE:-}}" in
  msys*|cygwin*|win*) H="${USERPROFILE:-${HOME:-}}"
    if [[ $PWD =~ ^/([a-z])(/.*)?$ ]]; then HERE="${BASH_REMATCH[1]^^}:${BASH_REMATCH[2]:-/}"
    elif [[ $PWD == /* ]]; then HERE="$(pwd -W 2>/dev/null)" || HERE="$PWD"; fi ;;   # /tmp, /usr: only Git Bash knows where they are (12 ms)
  *) H="${HOME:-${USERPROFILE:-}}" ;;
esac
H="${H//\\//}"
D="$H/.claude"; SHOW="~/.claude"; OLD=""      # SHOW: this folder as it is named to the user and to Claude; OLD: ~/.claude, when CLAUDE_CONFIG_DIR gives Claude Code another folder (lib/config-dir.sh)
SRC="${BASH_SOURCE[0]}"
case "$SRC" in */*) ;; *) SRC="./$SRC" ;; esac
LIB="${SRC%/*}/lib"        # the other parts of this script
[ -z "${CLAUDE_CONFIG_DIR:-}" ] || . "$LIB/config-dir.sh"
SI="$D/self-improve"
RULES="$D/rules"
SETTINGS="$SI/settings.md"
STATE="$RULES/self-improve-state.md"
LOG="$SI/log.md"
PAGE="$SI/notes.html"
COLD="$SI/notes"          # topic notes that are not loaded in every session; the index in the rules folder lists them
INDEX="$RULES/self-improve-index.md"
RELATED="$SI/related.txt"  # the words of example requests for a note, one line per note (lib/related.sh)
HIST="$SI/history.md"      # the last 100 changes the script made to notes, each with what it takes to undo it
INDEX_MARK='<!-- self-improve index: bookkeeping, not notes -->'
ROOT="${CLAUDE_PLUGIN_ROOT:-${SRC%/*}/..}"; ROOT="${ROOT//\\//}"
MARK='managed by self-improve'
TEMPLATE="$ROOT/skills/notes-page/scripts/notes-page.template.html"
STATE_MARK='<!-- self-improve state: bookkeeping, not notes -->'
EDITS_HEAD='Save these edits from my notes page ('      # a text copied from the notes page begins like this; see lib/page-edit.sh
# What Claude Code itself or another session sends arrives like a message of the user's: it begins like the first, or ends in the second. As JSON has it, and
# written so that bash and PowerShell read it alike; the prompt hook and the lock (lib/own.sh) both go by it. In a claude.ai project every message comes in a wrapper (WRAP), and only one like WRAP_OWN is the user's, not what another Claude, a tapped card or the app sends
SENT='(\\[nrt]| )*(<task-notification>|\[SYSTEM NOTIFICATION - NOT USER INPUT\]|<cross-session-message( |>|\\[nrt])|Another Claude session sent a message:(\\[nrt]| )*<agent-message from=)'
SENT_END='</side-sessions-event>'
WRAP='(\\[nrt]| )*(<(wake|relay|project_claude_message)[ >]|<coordinator-relay>|<system-note>|<session-context |A message from this project.{1,6}s coordinator session|The turn did not end: a tool call in your last message)'
WRAP_OWN='(\\[nrt]| )*<wake reason=\\"mention\\"[^<]*(<(project|thread) [^<]*|<message from=[^<]*</message>[^<]*)*<message trigger=\\"true\\" from=\\"human\\" trust=\\"principal\\"'
OWN_UNREAD='The record of this session could not be read to its end, so their answer is not known. Run it again. If it stays so, tell them, and change nothing.'
HAVE_INPUT=; BARE_NOTES=
INK=$'[^ \t\r\n\v\f]'     # in a pattern: the last character of a text. Not [^[:space:]]: with no language set, =~ in Git Bash takes the single byte A0 for a space, and an a with a grave accent and many other letters end in it
NO_SAVE='^[[:space:]]*-?[[:space:]]*no_save:[[:space:]]*(.*'"$INK"')[[:space:]]*$'     # a line of the settings that switches saving off for a folder

# ---------- dates (pure bash, no `date` program needed for the arithmetic) ----------
today() {  # sets T
  if [ -n "${SELF_IMPROVE_TODAY:-}" ]; then T="$SELF_IMPROVE_TODAY"; return; fi
  T=""
  printf -v T '%(%Y-%m-%d)T' -1 2>/dev/null
  case "$T" in [0-9][0-9][0-9][0-9]-[0-9][0-9]-[0-9][0-9]) ;; *) T="$(date +%Y-%m-%d 2>/dev/null)" ;; esac
}
is_date() { case "$1" in [0-9][0-9][0-9][0-9]-[0-9][0-9]-[0-9][0-9]) return 0 ;; *) return 1 ;; esac; }
add_days() {  # add_days YYYY-MM-DD N -> sets OUT
  local y=$((10#${1:0:4})) m=$((10#${1:5:2})) d=$((10#${1:8:2})) n=$2
  [ "$m" -le 2 ] && y=$((y - 1))
  local era=$(( y / 400 ))
  local yoe=$(( y - era * 400 )) mp=$(( (m + 9) % 12 ))
  local doy=$(( (153 * mp + 2) / 5 + d - 1 ))
  local z=$(( era * 146097 + yoe * 365 + yoe / 4 - yoe / 100 + doy + n ))
  era=$(( z / 146097 ))
  local doe=$(( z - era * 146097 ))
  yoe=$(( (doe - doe / 1460 + doe / 36524 - doe / 146096) / 365 ))
  y=$(( yoe + era * 400 ))
  doy=$(( doe - (365 * yoe + yoe / 4 - yoe / 100) ))
  mp=$(( (5 * doy + 2) / 153 ))
  d=$(( doy - (153 * mp + 2) / 5 + 1 ))
  m=$(( mp < 10 ? mp + 3 : mp - 9 ))
  [ "$m" -le 2 ] && y=$((y + 1))
  printf -v OUT '%04d-%02d-%02d' "$y" "$m" "$d"
}

# ---------- small helpers ----------
jfield() {  # jfield NAME -> sets V to the raw JSON string value in $INPUT (still escaped), or ""
  V=""
  local re="\"$1\"[[:space:]]*:[[:space:]]*\"(([^\"\\\\]|\\\\.)*)\""
  [[ $INPUT =~ $re ]] && V="${BASH_REMATCH[1]}"
}
norm() {  # norm PATH -> sets N: lower case, forward slashes, /c/ drive form, no trailing slash
  N="${1//\\//}"
  while [[ $N == *//* ]]; do N="${N//\/\///}"; done
  if (( BASH_VERSINFO[0] >= 4 )); then N="${N,,}"; elif [[ $N == *[[:upper:]]* ]]; then
    local c u=ABCDEFGHIJKLMNOPQRSTUVWXYZ l=abcdefghijklmnopqrstuvwxyz        # macOS's bash 3.2: no ${x,,}, and a hook starts no program for it
    for (( c = 0; c < 26; c++ )); do N="${N//${u:c:1}/${l:c:1}}"; done
  fi
  [[ $N =~ ^([a-z]):(/.*)?$ ]] && N="/${BASH_REMATCH[1]}${BASH_REMATCH[2]}"
  while [[ $N == */ && ${#N} -gt 1 ]]; do N="${N%/}"; done
}
newer() {  # newer A B -> true when file A was written after file B
  # bash before 4 compares whole seconds only: there a tie counts as newer, so that a change in the same second is not missed.
  # Most files are older: there that is asked first, and one look is enough.
  (( BASH_VERSINFO[0] > 3 )) || { [ "$1" -ot "$2" ] && return 1; [ -e "$1" ] && [ -e "$2" ] && return 0; }
  [ "$1" -nt "$2" ]
}
read_lines() {  # read_lines FILE -> fills array L (CR stripped, a byte-order mark in front dropped); empty when the file is missing
  L=()
  [ -f "$1" ] || return 0
  local line
  # stripped first and added then: inside L+=(...) Git Bash drops the \r out of the pattern and strips nothing
  while IFS= read -r line || [ -n "$line" ]; do line="${line%$'\r'}"; L+=("$line"); done < "$1"
  [ ${#L[@]} -gt 0 ] && L[0]="${L[0]#$'\xef\xbb\xbf'}"
  return 0
}
setting() {  # setting KEY DEFAULT -> sets V from settings.md (last matching line wins)
  V="$2"
  local line re="^[[:space:]]*-?[[:space:]]*$1:[[:space:]]*(.*$INK)[[:space:]]*$"
  for line in "${SET[@]}"; do [[ $line =~ $re ]] && V="${BASH_REMATCH[1]}"; done
}
load_settings() { read_lines "$SETTINGS"; SET=("${L[@]}"); }
state_get() {  # state_get KEY -> sets V ("" when absent)
  V=""
  local line re="^[[:space:]]*-?[[:space:]]*$1:[[:space:]]*([^[:space:]]+)"
  for line in "${ST[@]}"; do [[ $line =~ $re ]] && { V="${BASH_REMATCH[1]}"; return; }; done
}
read_input() { # INPUT = all of stdin
  [ -z "$HAVE_INPUT" ] || return 0
  HAVE_INPUT=1
  # bash's own `read` takes a pipe one byte per system call, which is slow on Windows when a prompt
  # carries a large paste. It only takes the first 1024 characters, enough for most prompts without
  # starting a program; if there is more, one `cat` reads the rest in large blocks.
  local more
  INPUT=""
  # Whether that was all, read itself says. Counting does not: the bash of a Mac stops after 1024 bytes, which are fewer characters as soon as one is not ASCII.
  if IFS= read -r -d '' -n 1024 INPUT; then
    more=$(cat 2>/dev/null; printf x) || true
    INPUT+=${more%x}
  fi
}
long_prompt() {  # for mode_prompt: sets prompt for a long paste, without a look at its middle (part: how much of each end); fails when the plain way has to do it
  # The pattern of jfield walks over every character: Git Bash needs 0.9 s for 500 KB, a Mac 0.03, so this is for Git Bash. After a space no escape is open, so
  # the first bare quote behind one, in the last part of the input, is where a string ends. It is the request if no other
  # string began before: inside a string a quote never follows a comma or a space, it has a backslash in front.
  local rest end re='^([^"\\]|\\.)*'
  [ "$slow" = 1 ] && [ "${#INPUT}" -gt 100000 ] && [[ ${INPUT:0:8000} =~ \"prompt\"[[:space:]]*:[[:space:]]*\" ]] || return 1
  rest="${INPUT#*"${BASH_REMATCH[0]}"}"
  [ "${#rest}" -gt 90000 ] || return 1
  end="${rest:$((${#rest} - 20000))}"; end="${end#* }"
  [[ ${rest:0:$((${#rest} - ${#end}))} != *[,[:space:]]\"* ]] || return 1
  [[ $end =~ $re ]] && end="${BASH_REMATCH[0]}"
  [ "${#end}" -ge "$part" ] || return 1
  end="${end:$((${#end} - part))}"; rest="${rest:0:$part}"
  prompt="${rest% *} \\n ${end#* }"
}
plain_words() {  # OUT = a request reduced to its plain words (no numbers, paths or small words), at most 8; N = how many
  local w ws=()
  OUT=""; N=0
  read -r -a ws <<< "$1"
  for w in "${ws[@]}"; do
    [ "$N" -ge 8 ] && break                      # the opening says what kind of request it is
    w="${w%[,.!;:?]}"
    [[ $w =~ ^[A-Za-z][A-Za-z_-]{0,15}$ ]] || continue
    [[ $w =~ ^(please|pls|now|ok|okay|then|and|just|go|lets|a|an|the|new|another|can|could|would|will|you|we|i|me|my|our|it|this|that|to|for|on|in|of|with|from|at|by|as|into)$ ]] && continue
    OUT+="${OUT:+ }$w"; N=$((N + 1))
  done
}
opening_key() {  # OKEY = the first four words as typed ("write a how-to for"), or "" when that is not a usable opening
  # Two requests with the same opening are alike even when only two of the four words carry meaning. Not when
  # the thing asked for is an everyday piece of code ("add a function to ..."): that is ordinary work.
  local ws=() w n=0
  OKEY=""
  read -r -a ws <<< "$1"
  for w in "${ws[@]}"; do
    w="${w%[,.!;:?]}"
    [ "$n" = 0 ] && [[ $w =~ ^(please|pls|now|ok|okay|then|and|just|also)$ ]] && continue
    [[ $w =~ ^[A-Za-z][A-Za-z_-]{0,15}$ ]] || { OKEY=""; return 0; }
    OKEY+="${OKEY:+ }$w"; n=$((n + 1))
    [ "$n" = 4 ] && break
  done
  [ "$n" = 4 ] || { OKEY=""; return 0; }
  [[ " $OKEY " =~ [[:space:]](functions?|methods?|class|tests?|flags?|options?|fields?|columns?|parameters?|arguments?|variables?|comments?|checks?|types?|lines?|files?|helpers?|property|attribute|constants?|logs?|logging|imports?|button|bugs?|errors?|typos?|notes?|it|this|that|them|me|us)[[:space:]] ]] && OKEY=""
  return 0
}
alike() {  # alike WORDS_A N_A WORDS_B N_B: same first word, and most words of the shorter one are in the other
  local a="$1" na="$2" b="$3" nb="$4" w n=0 min r
  [ "$na" -ge 3 ] && [ "$nb" -ge 3 ] || return 1
  [[ ${a%% *} == "${b%% *}" ]] || return 1
  # the same three opening words are enough, whatever follows ("add job called X that ...")
  if [ "$na" -ge 4 ] && [ "$nb" -ge 4 ]; then
    r=${a#* }; r=${r#* }; r=${r#* }
    [[ "$b " == "${a%"$r"}"* ]] && return 0
  fi
  min=$na; [ "$nb" -lt "$min" ] && min=$nb
  for w in $a; do [[ " $b " == *" $w "* ]] && n=$((n + 1)); done
  [ "$n" -ge $(( (min * 6 + 9) / 10 )) ]
}

skill_head() { # skill_head FILE: HEAD = the skill's name and description (its frontmatter), SNAME = its name
  # Only the frontmatter says what a skill is for. Its steps may mention anything: a route skill
  # whose step 2 writes a "rotated" date once passed for a skill that rotates keys.
  local l n=0 fm=0
  HEAD=""; SNAME=""
  while IFS= read -r l && [ "$n" -lt 20 ]; do
    l=${l%$'\r'}; n=$((n + 1))
    if [ "$l" = "---" ]; then fm=$((fm + 1)); [ "$fm" -ge 2 ] && break; continue; fi
    [ "$fm" = 0 ] && [ "$n" -gt 12 ] && break         # no frontmatter: the first 12 lines stand in for it
    HEAD+=" $l"
    [ -z "$SNAME" ] && [[ $l == name:* ]] && SNAME=${l#name:}
  done < "$1"
}
has_verb() {  # has_verb TEXT STEM: does a word in TEXT begin with STEM, the first letters of a verb without its blank ("rollba")? "relationship" does not say ship. The caller has case switched off
  local re="(^|[^a-z0-9'])"
  if [[ $2 =~ ^(re|on|off|roll|back|cherry|fail|cut|tear|spin)([a-z]+)$ ]]; then re+="${BASH_REMATCH[1]}[ -]?${BASH_REMATCH[2]}"; else re+="$2"; fi      # "roll back", "roll-back" and "rollback" are one verb
  [[ $1 =~ $re ]]
}
note_repo() { # note_repo DIR: remember that DIR holds repo-only notes (one folder per line in repos.list)
  local d="${1%/}" line
  [ -n "$d" ] && [ -d "$SI" ] || return 0
  if [ -f "$SI/repos.list" ]; then
    read_lines "$SI/repos.list"
    for line in "${L[@]}"; do [ "$line" = "$d" ] && return 0; done
  fi
  printf '%s\n' "$d" >> "$SI/repos.list" 2>/dev/null
}
prune_repos() { # forget folders whose notes file is gone
  [ -f "$SI/repos.list" ] || return 0
  local line changed=0
  read_lines "$SI/repos.list"; W=()
  for line in "${L[@]}"; do if [ -f "$line/CLAUDE.local.md" ]; then W+=("$line"); else changed=1; fi; done
  [ "$changed" = 1 ] && write_file "$SI/repos.list"
  return 0
}
prune_seen() {  # keep seen.log short: nothing older than 90 days, at most 300 lines
  [ -f "$SI/seen.log" ] && is_date "$T" || return 0
  local line cut n=0 skip changed=0
  add_days "$T" -90; cut="$OUT"
  read_lines "$SI/seen.log"
  skip=$(( ${#L[@]} - 300 ))
  W=()
  for line in "${L[@]}"; do
    n=$((n + 1))
    if [ "$n" -le "$skip" ] || [[ ${line:0:10} < $cut ]]; then changed=1; continue; fi
    W+=("$line")
  done
  [ "$changed" = 1 ] && write_file "$SI/seen.log"
  return 0
}
prune_once() {  # drop done-once lines a personal skill covers by now, and lines older than 90 days
  [ "${#ONCE[@]}" -gt 0 ] || return 0
  local line q stem f n keep changed=0 cut=""
  is_date "$T" && { add_days "$T" -90; cut="$OUT"; }
  shopt -s nocasematch
  W=()
  for line in "${ST[@]}"; do
    keep=1
    if [[ $line == "- "*" asked: \""* ]]; then
      # not repeated in 90 days: not worth a skill, and the list has room for 15 lines only
      [ -n "$cut" ] && is_date "${line:2:10}" && [[ ${line:2:10} < $cut ]] && keep=0
      q="${line#*\"}"; q="${q%\"*}"
      if [[ $q =~ (release|deploy|ship|publish|roll[[:space:]-]?back|roll[[:space:]-]?out|hotfix|migrat|bump|backport|cherry.?pick|rotate|provision|onboard|upgrade|promote|backfill|fail.?over|cut.?over|restore|back[[:space:]-]?up|renew|revoke|decommission|retire|archive|offboard|drain|scale|resync|reindex|rebuild|restart|redeploy|snapshot|purge|tear[[:space:]-]?down|spin[[:space:]-]?up|replay|reprocess|rebalance|uncordon|cordon) ]]; then
        stem="${BASH_REMATCH[1]}"; stem="${stem//[ -]/}"; stem="${stem:0:6}"
        for f in "$D"/skills/*/SKILL.md; do
          [ -f "$f" ] || continue
          [ -d "${f%/SKILL.md}/.claude-plugin" ] && continue
          skill_head "$f"; has_verb "$HEAD" "$stem" && { keep=0; break; }
        done
      fi
    fi
    if [ "$keep" = 1 ]; then W+=("$line"); else changed=1; fi
  done
  shopt -u nocasematch
  if [ "$changed" = 1 ]; then write_file "$STATE"; load_state; fi
  return 0
}
load_state() {
  read_lines "$STATE"; ST=("${L[@]}")
  ONCE=()
  local line in_once=0
  for line in "${ST[@]}"; do
    case "$line" in
      "## Done once"*) in_once=1 ;;
      "## "*) in_once=0 ;;
      "- "*) [ "$in_once" = 1 ] && ONCE+=("$line") ;;
    esac
  done
}
write_file() {  # write_file FILE [FORM]: replace FILE with the lines in array W, through a temp file in the plugin folder; FORM as file_form gives it
  local line tmp="$SI/write.tmp.$$" rc cr="" end=$'\n' bom="" f="$1" to n=0
  [ ! -e "$1" ] || [ -r "$1" ] || return 1                       # it could not be read, so what W holds is not what was in it
  while [ -L "$f" ] && [ "$n" -lt 20 ]; do n=$((n + 1))          # a link into the user's own dotfiles stays one. macOS before 12.3 has no `readlink -f`
    to="$(readlink "$f")" && [ -n "$to" ] || break
    case "$to" in /*|[A-Za-z]:*) f="$to" ;; *) f="${f%/*}/$to" ;; esac
  done
  case "${2:-}" in *c*) cr=$'\r' ;; esac; case "${2:-}" in *n*) end="" ;; esac; case "${2:-}" in *b*) bom=$'\xef\xbb\xbf' ;; esac
  [ -d "$SI" ] || mkdir -p "$SI" 2>/dev/null
  { { if [ -z "${2:-}" ]; then for line in "${W[@]}"; do printf '%s\n' "$line"; done
        elif [ "${#W[@]}" -gt 0 ]; then
          printf '%s%s' "$bom" "${W[0]}"; for line in "${W[@]:1}"; do printf '%s\n%s' "$cr" "$line"; done; [ -z "$end" ] || printf '%s\n' "$cr"
        fi; } > "$tmp"; } 2>/dev/null && mv -f "$tmp" "$f" 2>/dev/null
  rc=$?
  [ -e "$tmp" ] && rm -f "$tmp" 2>/dev/null
  return $rc
}
state_set() {  # state_set KEY VALUE NOTE: rewrite one line of the state file, keep everything else; fails when not written
  [ -f "$STATE" ] || return 1
  local line re="^[[:space:]]*-?[[:space:]]*$1:" done_it=0 rc
  read_lines "$STATE"          # read it again: another session, or this run, may have added a line
  W=()
  for line in "${L[@]}"; do
    if [ "$done_it" = 0 ] && [[ $line =~ $re ]]; then W+=("- $1: $2 ($3)"); done_it=1
    else W+=("$line"); fi
  done
  write_file "$STATE"; rc=$?
  read_lines "$STATE"; ST=("${L[@]}")
  return $rc
}
add_line() {  # add_line FILE TEXT: add one line at the end, whether or not the file ends in a newline
  [ -f "$1" ] || return 1
  read_lines "$1"
  W=("${L[@]}" "$2")
  write_file "$1"
}
ONCE_HEAD='Workflows done once with no skill yet. If the user asks for one again, do it, then make it a skill and remove its line.'
CLEANUP_NOTE='next notes-check reminder; the plugin hook handles this date'
DIGEST_NOTE='next weekly digest; the plugin hook handles this date'
write_state() {  # create the state file if it is missing
  [ -f "$STATE" ] && return 0
  mkdir -p "$RULES" 2>/dev/null || return 0
  local c g
  add_days "$T" 30; c="$OUT"
  add_days "$T" 7; g="$OUT"
  printf '%s\n# self-improve state\n- cleanup_due: %s (%s)\n- digest_due: %s (%s)\n\n## Done once\n%s\n' \
    "$STATE_MARK" "$c" "$CLEANUP_NOTE" "$g" "$DIGEST_NOTE" "$ONCE_HEAD" > "$STATE" 2>/dev/null
}
file_form() {  # file_form FILE -> FORM: what read_lines drops, so that a note file keeps it: c (Windows line ends), b (byte-order mark), n (no line break at the end)
  FORM=""; [ -f "$1" ] || return 0
  local line n=0 c=0 first=""
  while IFS= read -r line || { [ -n "$line" ] && FORM="n"; }; do
    [ "$n" = 0 ] && first="$line"; n=$((n + 1)); [ "${line%$'\r'}" = "$line" ] || c=$((c + 1))
  done < "$1"
  [ "$c" -gt 0 ] && { [ "$c" = "$n" ] || { [ -n "$FORM" ] && [ "$((c + 1))" = "$n" ]; }; } && FORM="c$FORM"
  [ "${first#$'\xef\xbb\xbf'}" = "$first" ] || FORM="b$FORM"
  return 0
}
is_fact() {  # true for a line in the fact format: "- text (2026-12, told by user)" or "... found by Claude ..."; with BARE_NOTES set, for any line that is a note on the notes page
  [ -n "$BARE_NOTES" ] && [[ $1 == -[[:space:]]*[![:space:]]* ]] && return 0
  [[ $1 == "- "*"("*20[0-9][0-9]-[0-9][0-9]*", told by user"*")"* || $1 == "- "*"("*20[0-9][0-9]-[0-9][0-9]*", found by Claude"*")"* ]]
}
has_notes() {  # true when at least one managed notes file exists
  local f first
  for f in "$RULES"/*.md "$COLD"/*.md; do
    [ -f "$f" ] || continue
    IFS= read -r first < "$f" || true
    [[ $first == *"$MARK"* ]] && return 0
  done
  return 1
}
paused() { # paused SESSION
  [ -n "$1" ] && [ -f "$SI/paused/$1" ] || return 1
  local first=""
  IFS= read -r first < "$SI/paused/$1" || true
  [[ $first == paused* ]]
}
repo_off() {  # repo_off DIR -> true when DIR is inside a repo listed as no_save; sets OFF_REPO
  OFF_REPO=""
  [ -n "$1" ] || return 1
  local line here
  local listed off=()
  norm "$1"; here="$N"
  for line in "${SET[@]}"; do
    if [[ $line =~ $NO_SAVE ]]; then
      listed="${BASH_REMATCH[1]}"; off+=("$listed"); norm "$listed"
      if [[ $here == "$N" || $here == "$N"/* ]]; then OFF_REPO="$listed"; return 0; fi
    fi
  done
  # the same folder can be reached through a link (/tmp and /var on a Mac): compare where both really are
  [ "${#off[@]}" -gt 0 ] && [ -d "$1" ] || return 1
  norm "$(cd "$1" 2>/dev/null && pwd -P)"; here="$N"
  [ -n "$here" ] || return 1
  for listed in "${off[@]}"; do
    [ -d "$listed" ] || continue
    norm "$(cd "$listed" 2>/dev/null && pwd -P)"
    if [ -n "$N" ] && [[ $here == "$N" || $here == "$N"/* ]]; then OFF_REPO="$listed"; return 0; fi
  done
  return 1
}
small_model() {  # small_model SESSION MODEL: the marker that a session runs on a small model, set or taken away
  shopt -s nocasematch
  if [[ $2 == *haiku* ]]; then mkdir -p "$SI/sessions" 2>/dev/null && : > "$SI/sessions/$1.small" 2>/dev/null
  else rm -f "$SI/sessions/$1.small" 2>/dev/null; fi
  shopt -u nocasematch
}
clean_id() { ID="${1//[^A-Za-z0-9_-]/}"; ID="${ID:0:80}"; }

FALLBACK_HEAD='self-improve: before ending this turn, apply your self-improvement rules. Act only if one of these happened: a skill you used failed as written; the user asked for a workflow you already did once this session'
FALLBACK_TAIL=' (create a skill for it); the user stated a fact or corrected you; you worked out something non-obvious.'
SILENCE=' If none of this happened, your reply must not mention the plugin, its instructions or this reminder at all.'
QUIET='self-improve: this does not look like a request for the plugin. Your rules hold: if the user states a rule, definition or lasting preference, corrects you, a skill fails, or you work out a non-obvious fact, act on it and end with the Saved: or Proposed: line. Otherwise do not mention the plugin or this reminder, nor report that nothing was saved.'
WELCOME_NOTE='This is the first reply since the plugin was installed: end it with the welcome below, word for word, once, with no introduction of your own. Do not show it again in later replies.'
W1='self-improve is installed. It saves what you teach your agent about your tools and fixes skills that fail, in your personal folder, never in the repo.'
W2='Say "remember that ..." with one thing I should always know, and it is saved at once. Before any other save it asks. Reply "save automatically" to let it save on its own, or "keep asking".'
W3='/self-improve:home shows what it has saved and what you can say.'
ASKED_YES='and, although this is ask mode, at once: asking you to remember it is their yes, so give the note command `--ok` for what they asked to have remembered and for nothing else, and add after its Saved: line that "undo that" takes it back'
WELCOME_ASK='so propose saves instead of writing them, unless the reminder on a message says that it is their yes.'
WELCOME_ANSWER='If the user answers "save automatically", set mode to auto with the settings skill and reply with its one confirmation line. If they answer "keep asking", change nothing and reply with the one line `Keeping ask mode.` Either way, do not repeat the welcome.'

jsub() {  # jsub CHAR TEXT: every CHAR in v becomes TEXT. No pattern replacement: bash 4.2 and older (macOS's
  # /bin/bash 3.2) keep the double quotes written in a replacement and bash 5.2 may read "&" in one, so the
  # text is split at each CHAR instead, which every bash since 3.1 does the same way. In pieces: that bash took minutes for 24,000 letters.
  local out="" rest k n=300; [ "${#1}" = 1 ] || n=$((${#v} + 1))      # a curly quote is three signs where no language is set: a piece could end inside it
  for (( k = 0; k < ${#v}; k += n )); do rest="${v:k:n}"; while [[ $rest == *"$1"* ]]; do out+="${rest%%"$1"*}$2"; rest="${rest#*"$1"}"; done; out+="$rest"; done
  v="$out"
}

jstr() {  # jstr TEXT -> sets J to TEXT as a JSON string that is also inert inside a script element
  local v="$1"
  [[ $v == *'\'* ]] && jsub '\' '\\'
  [[ $v == *'"'* ]] && jsub '"' '\"'
  [[ $v == *$'\t'* ]] && jsub $'\t' '\t'
  [[ $v == *[[:cntrl:]]* ]] && { local LC_ALL=C k p o=""; for (( k = 0; k < ${#v}; k += 300 )); do p="${v:k:300}"; o+="${p//[[:cntrl:]]/ }"; done; v="$o"; }  # in pieces, as in jsub; as bytes: in UTF-8 the bash of a Mac counts the joiner of an emoji as a control character
  [[ $v == *'<'* ]] && jsub '<' '\u003c'  # the JSON escape for an angle bracket, so the data cannot close the script element
  J="\"$v\""
}

hook_dir() {  # sets DIR to the project folder of the session whose hook JSON is in $INPUT
  DIR="${CLAUDE_PROJECT_DIR:-}"
  if [ -z "$DIR" ]; then jfield cwd; DIR="${V//\\\\//}"; fi
  DIR="${DIR//\\//}"
}
TOLD_STOP=' about above after again all also always and any are aren because been before being below between both but can cannot could did does doing done down during each either else every for from get gets had has have having here how into its just keep keeps kept like made make makes many may might more most much must need needs never new next none not now off once one only onto other our out over own per same shall should since some such than that the their them then there these they this those through too two under until upon use used uses using very via was way were what when where which while who whom whose why will with within without would yes yet you your told user claude repo repos file files line lines note notes goes before '

told_words() {  # told_words TEXT [lc] -> array KW: the words worth looking for (lower case, endings cut, no repeats, eight at most)
  local text="$1" w s
  KW=()
  if [ "${2:-}" = lc ]; then :
  elif (( BASH_VERSINFO[0] >= 4 )); then text="${text,,}"; else text="$(printf '%s' "$text" | tr '[:upper:]' '[:lower:]')"; fi
  text="${text//[!a-z0-9]/ }"
  for w in $text; do
    [ ${#w} -ge 3 ] || continue
    [[ $w == *[a-z]* ]] || continue
    [[ $TOLD_STOP == *" $w "* ]] && continue
    s="$w"
    case "$w" in
      *ing) [ ${#w} -ge 7 ] && s="${w%ing}" ;;
      *ed)  [ ${#w} -ge 6 ] && s="${w%ed}" ;;
      *es)  [ ${#w} -ge 6 ] && s="${w%es}" ;;
      *s)   [ ${#w} -ge 5 ] && [[ $w != *ss ]] && s="${w%s}" ;;
    esac
    [[ " ${KW[*]} " == *" $s "* ]] && continue
    KW+=("$s")
    [ ${#KW[@]} -ge 8 ] && break
  done
}

repo_root() {  # sets R to the repo root of DIR (or DIR itself outside git), forward slashes
  local dir="${1:-$HERE}" top
  top="$(git -C "$dir" rev-parse --show-toplevel 2>/dev/null)"
  R="${top:-$dir}"
  R="${R//\\//}"
  while [[ $R == */ && ${#R} -gt 1 ]]; do R="${R%/}"; done
}
main_root() {  # main_root DIR -> sets R to the repo's main folder (a worktree gives the repo it belongs to), found without starting git
  local p="${1//\\//}" line
  while [[ $p == */ && ${#p} -gt 1 ]]; do p="${p%/}"; done
  R="$p"
  while [ -n "$p" ] && [ "$p" != / ]; do
    if [ -d "$p/.git" ]; then R="$p"; return 0; fi
    if [ -f "$p/.git" ]; then
      R="$p"; line=""
      IFS= read -r line < "$p/.git" 2>/dev/null || true
      line="${line%$'\r'}"; line="${line#gitdir: }"; line="${line//\\//}"
      [[ $line == */.git/worktrees/* ]] || return 0; line="${line%%/.git/worktrees/*}"; R="$line"
      case "$line" in /*|[A-Za-z]:/*) ;; *) while [[ $line == ..* ]]; do p="${p%/*}"; line="${line#..}"; line="${line#/}"; done; R="$p${line:+/$line}" ;; esac; return 0      # git can write it relative to the worktree (worktree.useRelativePaths)
    fi
    case "$p" in */*) p="${p%/*}" ;; *) break ;; esac
    [[ $p =~ ^[A-Za-z]:$ ]] && break
  done
  return 0
}

if [ -z "$H" ]; then   # no home folder known: write nothing anywhere
  case "${1:-}" in
    prompt) printf '%s\n' "$FALLBACK_HEAD$FALLBACK_TAIL$SILENCE"; exit 0 ;;
    rules) exit 1 ;;
    session-start|page-refresh|tool-failed|pre-compact|subagent) exit 0 ;;
    --self-test|--speed) ;;
    *) echo "self-improve: no home folder found (HOME and USERPROFILE are both empty)"; exit 1 ;;
  esac
fi
# The parts a command needs. If one is missing, the hook's own fallback speaks, as it does when this script is missing.
load() { local p; for p in "$@"; do [ -f "$LIB/$p.sh" ] && . "$LIB/$p.sh" || return 1; done; }      # looked for first: in posix mode bash ends at once when it is not there
sync_kick() {  # sync_kick [start]: notes in step with the user's other computers, when that is switched on: in the background, nobody waits for it. After a save only when something changed
  load_settings; setting sync_folder off; [ "$V" != off ] || return 0
  if [ "${1:-}" = start ]; then [[ $INPUT != *'"agent_id"'* ]] && load sync && sync_say
  else newer "$RULES" "$SI/sync/state.txt" || newer "$COLD" "$SI/sync/state.txt" || return 0; fi
  ( trap '' HUP; bash "$SRC" sync auto < /dev/null > /dev/null 2>&1 & )
}
case "${1:-}" in
  prompt)                          load rules prompt related ;;
  session-start)                   load session-start team layers related note whole page memory agents track old-notes ;;
  rules)                           load rules ;;
  subagent)                        load rules team ;;
  page-refresh)                    load turn page note whole memory layers related track ;;
  tool-failed)                     load turn ;;
  pre-compact)                     load turn ;;
  page)                            load page note whole memory ;;
  page-edit)                       load page-edit page memory note whole history layers related switches track own ;;
  status)                          load status memory ;;
  pause|resume)                    load switches note whole ;;
  try-skill)                       load try try-commit stop note whole switches ;;
  repo-off|repo-on|repo-notes)     load switches note whole ;;
  own-memory)                      load memory ;;
  told)                            load told note whole ;;
  team-update)                     load team stop ;;
  team-news)                       load team note whole ;;
  note)                            load note whole history layers related switches track own ;;
  related)                         load related note whole ;;
  track|checked)                   load track note whole ;;
  stale)                           load track stale ;;
  history)                         load history note whole ;;
  undo)                            load history note whole layers related track own ;;
  sync)                            load sync sync-git stop note whole history layers related agents track team ;;
  sessions)                        load sessions note whole ;;
  import)                          load import note whole history layers related switches track own ;;
  agents|agent-start)              load agents whole ;;
  agent-save)                      load agents note whole history layers related switches track own ;;
  own-edit)                        load own note whole ;;
  old-notes)                       load old-notes note whole history layers related track ;;
  --self-test|--speed)             load checks ;;
esac || { return 3 2>/dev/null || exit 3; }
case "${1:-}" in
  prompt)        read_input
                 [[ $INPUT == *"$EDITS_HEAD"* ]] && load page-edit page memory note whole history layers related switches track own && mode_page_paste && exit 0
                 mode_prompt; exit 0 ;;
  session-start) mode_session_start; sync_kick start; exit 0 ;;
  rules)         mode_rules; exit $? ;;
  subagent)      mode_subagent; exit 0 ;;
  page-refresh)  mode_page_refresh; exit 0 ;;
  tool-failed)   mode_tool_failed; exit 0 ;;
  pre-compact)   mode_pre_compact; exit 0 ;;
  page)          shift; mode_page "$@" ;;
  page-edit)     mode_page_edit ;;
  status)        mode_status "${2:-}" "${3:-}" ;;
  pause)         mode_pause paused "${2:-}" ;;
  resume)        mode_pause resumed "${2:-}" ;;
  try-skill)     shift; mode_try_skill "$@"; exit $? ;;
  repo-off)      mode_repo off "${2:-}" ;;
  repo-on)       mode_repo on "${2:-}" ;;
  repo-notes)    mode_repo_notes "${2:-}" ;;
  own-memory)    mode_own_memory "${2:-}" ;;
  told)          mode_told "${2:-}" ;;
  team-update)   mode_team_update ;;
  team-news)     mode_team_news "${2:-}"; exit 0 ;;
  note)          shift; mode_note "$@" && sync_kick ;;
  track)         mode_track "${2:-}" "${3:-}" ;;
  stale)         mode_stale "${2:-}" ;;
  checked)       mode_checked "${2:-}" ;;
  related)       mode_related ;;
  history)       mode_history "${2:-}" ;;
  undo)          shift; mode_undo "$@" && sync_kick ;;
  sync)          shift; mode_sync "$@" ;;
  sessions)      shift; mode_sessions "$@" ;;
  import)        shift; mode_import "$@" && sync_kick ;;
  agents)        shift; mode_agents "$@" ;;
  agent-start)   mode_agent_start "${2:-}"; exit 0 ;;
  agent-save)    shift; mode_agent_save "$@" && sync_kick; exit $? ;;
  old-notes)     mode_old_notes "${2:-}" && sync_kick ;;
  own-edit)      read_input; mode_own_edit "${2:-0}" ;;
  --self-test)   self_test ;;
  --speed)       speed_test ;;
  *) echo "usage: si.sh <command>; the commands are listed at the top of $SRC" >&2; exit 64 ;;
esac
