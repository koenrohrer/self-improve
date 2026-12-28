# self-improve helper, one part: adding, replacing and removing a note. si.sh loads it and says for which commands.

# ---------- writing a note ----------
# One command does what the capture skill used to spell out step by step: where the file is, its first
# lines, the month and the source, the cap, the change log and the check for secrets. It runs under a
# lock, so two sessions that add to one file at the same moment both keep their line. Claude decides
# what is worth a note and which topic it belongs to; the rest is here, where it cannot be got wrong.
#
#   si.sh note <topic|repo> [--found "<check>"] [--replace "<part of the old line>"] [--from "<where it came from>"] [--with "<requests that need it>"] [--ok] [--answer "<the user's words>"] [--session ID] [--dir DIR]   (facts on stdin, one per line)
#   --with: a few requests that need the note, by whose words the prompt hook knows it (related_notes)
#   --exact: the topic is the name of a file as it is, and the line to replace or remove is given whole; for an edit from the notes page
#   si.sh note <topic|repo> --remove "<part of the line>" [--ok] [--answer "<the user's words>"] [--session ID] [--dir DIR]
note_off() {  # note_off SESSION DIR ASKED -> false, with the line for Claude printed, when saving is off and the user did not ask for this one; OTHERWISE is set when it is off and they did
  OTHERWISE=""
  if paused "$1"; then
    [ "$3" = 1 ] || { echo "Not saved: saving is paused for this session. If the user asked in so many words for this one thing to be remembered, run the command again with --asked."; return 1; }
    OTHERWISE="Saving is otherwise paused."
  elif repo_off "$2"; then
    [ "$3" = 1 ] || { echo "Not saved: saving is switched off for this repo. If the user asked in so many words for this one thing to be remembered, run the command again with --asked."; return 1; }
    OTHERWISE="Saving is otherwise off in this repo."
  fi
  return 0
}
lock_take() { ( set -C; : > "$SI/note.lock" ) 2>/dev/null; }      # bash creates the file itself, and only if nothing has that name
lock_drop() { rm -f "$SI/note.lock" 2>/dev/null || rmdir "$SI/note.lock" 2>/dev/null; }      # a folder: the lock of 0.2.112 and before
note_lock() {  # note_lock [TRIES]: the lock is a file, not a folder: the mkdir of Ubuntu 26.04 (uutils) can succeed for two at once; wait up to about 6 seconds (TRIES tenths of a second), and take over one that is older than a minute
  local i=0 max="${1:-60}" me="${BASHPID:-$(exec sh -c 'echo $PPID')}"      # macOS: its bash 3.2 has no BASHPID, and $$ is another process when the lock is taken in ( )
  mkdir -p "$SI" 2>/dev/null
  while ! lock_take; do
    i=$((i + 1))
    if [ "$i" -gt "$max" ]; then
      if [ -n "$(find "$SI/note.lock" -maxdepth 0 -mmin +1 2>/dev/null)" ]; then lock_drop; i=0; continue; fi
      return 1
    fi
    sleep 0.1 2>/dev/null || sleep 1
  done
  NOTE_LOCKED="$me"
  return 0
}
note_unlock() {  # only the process that took the lock gives it back, and only once: when a signal comes, a child that is just starting runs its parent's trap too, and the lock may be the next program's by then
  [ "${NOTE_LOCKED:-0}" != 0 ] || return 0
  trap '' HUP INT TERM                                         # a signal waits meanwhile, so that no lock stays; no caller has a trap of its own on these three
  [ "$NOTE_LOCKED" = "${BASHPID:-$(exec sh -c 'echo $PPID')}" ] && { NOTE_LOCKED=0; lock_drop; }
  NOTE_LOCKED=0; trap - HUP INT TERM
}
fact_text() {  # fact_text LINE -> FT = the fact without its leading "- " and its closing "(2026-12, told by user)"
  FT="${1#- }"
  local re='^(.*'"$INK"')[[:space:]]*\(20[0-9][0-9]-[0-9][0-9], (told by user[^)]*|found by Claude[^)]*)\)[[:space:]]*$'
  [[ $FT =~ $re ]] && FT="${BASH_REMATCH[1]}"
  return 0
}
whole_notes() {  # whole_notes [1]: in L, a note that goes on in indented lines right behind it becomes one line, its source at the end; TALL[i] = how many lines of the file entry i is, nothing for one. With 1, or BARE_NOTES set, every line with a dash is a note; otherwise an indented list belongs only to a line in the fact format, since the list may be the user's own
  local BARE_NOTES="${1:-$BARE_NOTES}" l t n=-1 open=0 out=() src
  TALL=(); printf -v t '%s\n' "${L[@]}"; [[ $t == *$'\n'[[:blank:]]* ]] || return 0      # nearly every file: no indented line, each entry is one line
  for l in "${L[@]}"; do
    if [ "$open" = 1 ] && [[ $l == [[:blank:]]*[![:space:]]* ]]; then
      t="${l#"${l%%[![:space:]]*}"}"
      if [[ $t != [-*+][[:space:]]* ]] || is_fact "${out[$n]}"; then
        fact_text "${out[$n]}"; src="${out[$n]#"- $FT"}"; [ "$src" != "${out[$n]}" ] || src=""
        out[$n]="${out[$n]%"$src"} ${t%"${t##*[![:space:]]}"}$src"; TALL[$n]=$((TALL[$n] + 1)); continue
      fi
    fi
    n=$((n + 1)); out[$n]="$l"; TALL[$n]=1; open=0; [[ $l != -[[:space:]]*[![:space:]]* ]] || open=1
  done
  L=(${out[@]+"${out[@]}"})
}
whole_from() { L=("$@"); whole_notes; fact_text "${L[0]}"; }  # whole_from LINE...: FT = the words of the note in the first line, with the indented lines behind it
note_secret() {  # note_secret TEXT -> true when the secret guard would refuse it; KIND says what it looks like; 2 when the guard did not answer
  KIND=""
  local g="$ROOT/hooks/secret-guard.sh" out
  [ -f "$g" ] || return 2
  jstr "$1"
  out="$(printf '{"tool_name":"Write","tool_input":{"file_path":"/.claude/rules/note.md","content":%s}}' "$J" | bash "$g" --signed 2>/dev/null)"
  [ $? = 42 ] || return 2      # 42 is its sign that it got to its end; one that is empty or cut short ends with 0 and says nothing
  [[ $out == *'"deny"'* ]] || return 1
  KIND="a secret"
  [[ $out =~ looks\ like\ it\ contains\ ([^.]*)\. ]] && KIND="${BASH_REMATCH[1]}"
  return 0
}
unproven() { note_secret "$1" || [ $? = 2 ]; }      # for what is only shown: a secret, or the guard did not answer
SY_AT='@([~/\]|[A-Za-z]:|.*\.\.[/\])'
sync_fact() {  # a note that may leave or come in: in the note format, not endless, and without signs that cannot be seen: control signs, those that turn the direction of writing, and those that can hold a hidden text.
  # Nor with an @ in front of a path that leads out of the notes: Claude Code loads the file that such a line names, into every session and without asking
  is_fact "$1" && [[ ! $1 =~ $SY_AT ]] || return 1
  local LC_ALL=C
  [ "${#1}" -le 4000 ] && [[ ${1//$'\t'/} != *[[:cntrl:]]* && $1 != *$'\xc2'[$'\x80'-$'\x9f'$'\xad']* && $1 != *$'\xe2\x80'[$'\x8b'$'\x8e'$'\x8f'$'\xa8'-$'\xae']* && $1 != *$'\xe2\x81'[$'\xa0'-$'\xaf']* && \
    $1 != *$'\xef\xb8'[$'\x80'-$'\x8d']* && $1 != *$'\xef\xbb\xbf'* && $1 != *$'\xf3\xa0'* ]]
}
sync_name() {  # a topic whose file every system can hold: con.md and the like are devices on Windows
  [[ $1 =~ ^[a-z0-9][a-z0-9-]*$ && ${#1} -le 60 && ! $1 =~ ^(con|prn|aux|nul|com[0-9]|lpt[0-9])$ ]]
}
sync_gone() {  # sync_gone TOPIC OLD NEW -> adds to UNSENT, for the reply, when sync may share OLD and not NEW, which takes its place: on the user's other computers the note then goes without a word
  local BARE_NOTES="" why
  setting sync_folder off; [ "$V" != off ] && sync_name "$1" && sync_fact "$2" || return 0
  if ! sync_fact "$3"; then
    if ! is_fact "$3"; then why="has no date and source"
    elif [[ $3 =~ $SY_AT ]]; then why="has an @ in front of a path"
    elif (LC_ALL=C; [ "${#3}" -gt 4000 ]); then why="is longer than 4,000 characters"
    else why="holds signs that cannot be seen"; fi
  else      # with the guard on, NEW has been through it already
    setting secret_guard on; [ "$V" = off ] || return 0
    local -x SECRET_GUARD_IGNORE_SETTINGS=1; unproven "$3" || return 0; why="looks like it contains a secret, or could not be checked for one"
  fi
  UNSENT+="Say so in one sentence: sync is on, and the old line goes from the user's other computers too, but the new one stays on this one, because it $why. Worded without that, it gets there."$'\n'
}
has_text() {  # has_text FILE: more in it than front matter, blanks and <!-- comments -->? Claude Code passes over a CLAUDE.md without, as if it were not there. A file that cannot be read counts as one with text
  local l in="" front=""      # front: 1 from a first line --- to the next ---, wherever in a line that stands
  [ -r "$1" ] || return 0
  while IFS= read -r l || [ -n "$l" ]; do
    if [ -z "$front" ]; then front=0; [[ ${l#$'\xef\xbb\xbf'} =~ ^---[[:space:]]*$ ]] && { front=1; continue; }
    elif [ "$front" = 1 ]; then [[ $l == *---* ]] || continue; l="${l#*---}"; front=0; fi
    while :; do
      if [ -n "$in" ]; then [[ $l == *'-->'* ]] || break; l="${l#*-->}"; in=""; fi
      [[ $l == *[![:space:]]* ]] || break
      l="${l#"${l%%[![:space:]]*}"}"; [[ $l == '<!--'* ]] || return 0
      l="${l#<!--}"; in=1
    done
  done < "$1"
  [ -n "$in" ] || [ "$front" = 1 ]      # without an end, both are text
}

ends_agents() {  # ends_agents DIR D: does a file in folder D keep Claude Code from loading any AGENTS.md? The CLAUDE.md of the folder in use does not; nor, above DIR, that of ~/.claude when CLAUDE_CONFIG_DIR names another
  local s
  for s in CLAUDE.md .claude/CLAUDE.md CLAUDE.local.md; do
    [ -f "$2/$s" ] && ! [ "$2/$s" -ef "$D/CLAUDE.md" ] && { [[ $2/ == "$1"/* ]] || ! [ "$2/$s" -ef "$H/.claude/CLAUDE.md" ]; } && has_text "$2/$s" && return 0
  done
  return 1
}
agents_md() {  # agents_md DIR, before the first CLAUDE.local.md there: with one, Claude Code no longer loads AGENTS.md by itself. AG = the lines that load it again, ABOVE = one in a folder further up, FAR = one that a session in a subfolder or in a worktree inside the repo loses. tree = the main folder, when DIR is a worktree: a session in one inside it passes over all from there up to it
  local d="$1" s re='"instructionFiles"[[:space:]]*:[[:space:]]*"([^"]*)"'
  AG=(); ABOVE=""; FAR=""
  while :; do
    ends_agents "$1" "$d" && { AG=(); ABOVE=""; break; }      # it was not loaded before either
    for s in AGENTS.md .claude/AGENTS.md; do
      [ -f "$d/$s" ] || continue
      if [ "$d" = "$1" ]; then AG+=("@$s"); else ABOVE="${ABOVE:-$d/$s}"; fi
    done
    [ "$d" = "$1" ] && [ -n "$tree" ] && [[ $1 == "$tree"/* ]] && d="$tree"
    [[ $d == */* ]] && d="${d%/*}" || break
    [ -n "$d" ] || break
  done
  [ -n "${AG[*]}$ABOVE" ] || agents_far "$1"
  [ -n "${AG[*]}$ABOVE$FAR" ] && [ -f "$D/settings.json" ] && [[ $(<"$D/settings.json") =~ $re ]] && [ "${BASH_REMATCH[1]}" != claude-md-or-agents-md ] && { AG=(); ABOVE=""; FAR=""; }      # the user chose which of the two files load
  return 0
}
agents_far() {  # agents_far DIR: FAR, for a DIR whose own first notes file needs no line for AGENTS.md
  local d f top="" n=0
  while IFS= read -r -d '' f; do
    [[ $f == */ ]] && { top="${f%/}"; continue; }      # from here on: the files of this worktree
    d="${f%/*}"; d="${d%/.claude}"; [ -f "$f" ] && [ "$d" != "$1" ] || continue
    while [ -n "$d" ]; do
      ends_agents "$1" "$d" && continue 2
      [ "$d" = "$top" ] && d="$1"
      [ "$d" = "$1" ] && [ -n "$tree" ] && [[ $1 == "$tree"/* ]] && d="$tree"
      [[ $d == */* ]] && d="${d%/*}" || break
    done
    n=$((n + 1)); FAR="${FAR:-$f}"
  done < <(for d in "$1/" "$1"/.claude/worktrees/*/ "$1"/.worktrees/*/; do
    [ "$d" = "$1/" ] || { [ -d "$d" ] && printf '%s\0' "$d"; } || continue
    git -C "$d" ls-files -z -- AGENTS.md '*/AGENTS.md' 2>/dev/null | while IFS= read -r -d '' f; do printf '%s\0' "$d$f"; done
  done)
  [ "$n" -gt 1 ] && FAR+=" (and $((n - 1)) more)"
  return 0
}
note_target() {  # note_target TOPIC -> NT_FILE, NT_SHOWN (as told to the user), NT_NAME (file name): where the topic's notes live
  local name="$1" first=""
  NT_FILE="$RULES/$name.md"
  if [ -f "$NT_FILE" ]; then
    IFS= read -r first < "$NT_FILE" || true
    [[ $first == *"$MARK"* ]] || { name="$name-notes"; NT_FILE="$RULES/$name.md"; }   # the user's own file: leave it alone
  fi
  NT_SHOWN="$SHOW/rules/$name.md"
  # a topic that is loaded only when needed
  if [ ! -f "$NT_FILE" ] && [ -f "$COLD/$name.md" ]; then NT_FILE="$COLD/$name.md"; NT_SHOWN="$SHOW/self-improve/notes/$name.md"; fi
  NT_NAME="$name.md"
}

mode_note() {
  local where="${1:-}" check="" replace="" remove="" from="" with="" answer="" okd=0 asked=0 exact=0 otherwise="" sid="" dir="$HERE"
  shift 2>/dev/null || true
  while [ "$#" -gt 0 ]; do
    case "$1" in
      --found)   check="${2:-}"; shift ;;
      --replace) replace="${2:-}"; shift ;;
      --remove)  remove="${2:-}"; shift ;;
      --from)    from="${2:-}"; shift ;;
      --answer)  answer="${2:-}"; shift ;;
      --with)    with="${2:-}"; shift ;;
      --ok)      okd=1 ;;
      --asked)   asked=1 ;;
      --exact)   exact=1 ;;
      --session) clean_id "${2:-}"; sid="$ID"; shift ;;
      --dir)     dir="${2:-}"; shift ;;
      *) echo "Not saved: unknown option $1. Usage: si.sh note <topic|repo> [--found \"<check>\"] [--replace \"<part of the old line>\"] [--remove \"<part of the line>\"] [--from \"<where it came from>\"] [--with \"<requests that need it>\"] [--ok] [--answer \"<the user's words>\"] [--asked], with the fact on stdin."; return 2 ;;
    esac
    shift
  done
  dir="${dir//\\//}"
  [[ $check == *[[:cntrl:]]* || $check == *[![:ascii:]]* ]] && check="$(LC_ALL=C; c="${check//[[:cntrl:]]/ }"; c="${c//$'\xc2'[$'\x80'-$'\x9f']/ }"; c="${c//$'\xe2\x80'[$'\xa8\xa9']/ }"; c="${c//$'\xe2\x80'[$'\xaa'-$'\xae']/}"; printf '%s' "${c//$'\xe2\x81'[$'\xa6'-$'\xa9']/}")"
    # one fact, one line: a line break in the check would write a second one, nor may it steer a terminal or turn the reading direction. As bytes, see jstr
  today; is_date "$T" || { echo "Not saved: the date could not be read."; return 1; }
  load_settings
  # saving is off: nothing is saved, except the one thing the user asked for in so many words (--asked)
  note_off "$sid" "$dir" "$asked" || return 0
  otherwise="$OTHERWISE"
  local mode cap
  setting mode auto; mode="$V"
  setting cap 30; cap="$V"; [[ $cap =~ ^[0-9]+$ ]] || cap=30

  # the facts: one per line of stdin
  local facts=() line
  if [ -z "$remove" ]; then
    while IFS= read -r line || [ -n "$line" ]; do
      line="${line%$'\r'}"; line="${line#$'\xEF\xBB\xBF'}"      # PowerShell puts a byte order mark in front of what it pipes
      line="${line#"${line%%[![:space:]]*}"}"; line="${line%"${line##*[![:space:]]}"}"
      [ -n "$line" ] || continue
      fact_text "$line"; [ -n "$FT" ] && facts+=("$FT")
    done
    [ "${#facts[@]}" -gt 0 ] || { echo "Not saved: no fact was given. Put it on stdin, one fact per line."; return 2; }
    # --from: where the fact came from, for the change log only; one short line
    from="${from//[$'\r\n\t']/ }"; from="${from#"${from%%[![:space:]]*}"}"; from="${from%"${from##*[![:space:]]}"}"; from="${from:0:120}"
    local sure=0
    for line in "${facts[@]}" "$check" "$from" "$with"; do
      [ -n "$line" ] || continue
      note_secret "$line" && sure=0 || sure=$?
      if [ "$sure" = 2 ]; then
        load_settings; setting secret_guard on
        [ "$V" = off ] && continue
        echo "Not saved: the check for secrets did not answer, and nothing is saved unchecked. Tell the user in one line; /self-improve:doctor finds the cause."
        return 0
      elif [ "$sure" = 0 ]; then
        echo "Not saved: the text looks like it contains $KIND. A secret value is never saved. Save where it lives instead (the name of the variable, or the vault path), and tell the user in one line that the value was left out."
        return 0
      fi
    done
    [ -n "$replace" ] && [ "${#facts[@]}" -gt 1 ] && { echo "Not saved: --replace takes one fact."; return 2; }
  fi

  # the file
  local f shown name topic=""
  shopt -s nocasematch
  if [[ $where == repo ]]; then
    shopt -u nocasematch
    line="$(mode_repo_notes "$dir")"
    if [[ $line == *TRACKED* ]]; then
      echo "Not saved: git tracks CLAUDE.local.md in this repo, so it is the team's file. Show the user the line and wait for their OK before writing it there."
      return 0
    fi
    f="${line##*The file is }"; f="${f%.}"
    [[ $line == *"write the file in "* ]] && { f="${line##*write the file in }"; f="${f%.}/CLAUDE.local.md"; }
    [[ $f == */CLAUDE.local.md ]] || f="${dir%/}/CLAUDE.local.md"
    shown="CLAUDE.local.md"; name="CLAUDE.local.md"
  else
    shopt -u nocasematch
    name="${where%.md}"
    if (( BASH_VERSINFO[0] >= 4 )); then name="${name,,}"; else name="$(printf '%s' "$name" | tr '[:upper:]' '[:lower:]')"; fi
    name="${name//[^a-z0-9]/-}"
    while [[ $name == *--* ]]; do name="${name//--/-}"; done
    name="${name#-}"; name="${name%-}"
    if [ "$exact" = 1 ]; then      # with .md behind it, since "repo" is a repo's own notes. Only a file that is there, in one of the two notes folders: the name goes into a path as it is, and on Windows a \ leads out of a folder too
      where="${where%.md}"; [[ $where != *[/\\]* ]] && { [ -f "$RULES/$where.md" ] || [ -f "$COLD/$where.md" ]; } || { echo "Not changed: no notes file has exactly this name."; return 2; }
      name="$where"
    fi
    case "$name" in ""|self-improve-state|claude) echo "Not saved: name the topic (the tool or activity the fact is about, such as portkey or releases), or repo for a fact that holds only in this repo."; return 2 ;; esac
    topic="$name"
    note_target "$topic"; f="$NT_FILE"; shown="$NT_SHOWN"; name="$NT_NAME"
  fi

  # ask mode: nothing is written until the user has said yes
  local stamp="${T:0:7}" new=() src="told by user"
  [ -n "$check" ] && src="found by Claude, check: \`$check\`"
  for line in "${facts[@]}"; do new+=("- $line ($stamp, $src)"); done
  if [ "$mode" = ask ] && [ -z "$remove" ] && { [ "$okd" = 0 ] || [ -z "$replace" ]; }; then      # with --ok a new fact is written only after a yes (ok_given in lib/own.sh; with --replace below, once the old line is known); each one proposed is written down for the next message
    local i yes=() why="" WHY OK_OLD OK_JUST OK_YES OK_N OK_TALK OK_SAID OK_MSG TK_N TK_LAST TK_SAID
    clean_id "${CLAUDE_CODE_SESSION_ID:-$sid}"; line="$ID"
    [ "$okd" = 0 ] || [ -z "$line" ] || ok_read "$line"
    for i in "${!facts[@]}"; do
      if [ "$okd" = 1 ] && ok_given "${facts[$i]}" "$line"; then yes+=("${new[$i]}"); continue; fi
      [ "$okd" = 0 ] || why="$WHY"
      echo "Proposed: ${new[$i]#- } -> $shown${replace:+ (replacing the line containing \"$replace\")}"; ok_proposed "${facts[$i]}" "$line"
    done
    [ "$okd" = 0 ] && { echo "Ask mode: nothing was written. End your reply with the Proposed line and run this again with --ok after the user agrees${replace:+, and with --answer \"<their words>\" when the old line is one they told you}."; return 0; }
    [ -z "$why" ] || echo "Ask mode: what is Proposed here was not written. $why"
    [ "${#yes[@]}" -gt 0 ] || return 0
    new=("${yes[@]}")
  elif [ "$mode" = ask ] && [ "$okd" = 0 ]; then
    echo "Proposed: remove the line containing \"$remove\" -> $shown"
    echo 'Ask mode: nothing was written. End your reply with the Proposed line and run this again with --ok after the user agrees, and with --answer "<their words>" when the old line is one they told you.'
    return 0
  fi

  note_lock || { echo "Not saved: another session is writing notes and did not finish. Try again."; return 1; }
  trap note_unlock EXIT
  # The lock may have been waited for, and saving may have been paused or switched off in the meantime: look again
  # now that it is held. Pausing takes the same lock, so nothing is written after a pause has been confirmed.
  if [ -z "$otherwise" ]; then
    load_settings
    note_off "$sid" "$dir" "$asked" || { note_unlock; return 0; }
    otherwise="$OTHERWISE"
  fi
  MOVED_OUT=(); one_place; local moved=("${MOVED_OUT[@]}")      # topics may leave the loaded notes here already: said below, with those of the save itself
  # Look again where the topic lives now that the lock is held: another session may have moved its file in the meantime.
  if [ -n "$topic" ]; then note_target "$topic"; f="$NT_FILE"; shown="$NT_SHOWN"; name="$NT_NAME"; fi
  mkdir -p "$RULES" "$SI" 2>/dev/null
  [ -f "$LOG" ] || : > "$LOG" 2>/dev/null
  track_write "$dir"                                     # what came up until now belongs to the notes as they are now
  file_form "$f"; read_lines "$f"
  local cur=("${L[@]}") i hits=() n out=() said=() k low ops=()
  # --remove and --replace name a line by a part of it
  if [ -n "$remove$replace" ]; then
    low="$remove$replace"; L=("${cur[@]}"); whole_notes; local all=("${L[@]}")
    shopt -s nocasematch
    for (( i = 0; i < ${#all[@]}; i++ )); do
      is_fact "${all[$i]}" && [[ ${all[$i]} == *"$low"* ]] && { [ "$exact" = 0 ] || [ "${all[$i]}" = "$low" ]; } && hits+=("$i")
    done
    shopt -u nocasematch
    if [ "${#hits[@]}" != 1 ]; then
      if [ "${#hits[@]}" = 0 ]; then echo "Not changed: no note in $shown contains \"$low\". Its notes:"; else echo "Not changed: ${#hits[@]} notes in $shown contain \"$low\". Give a part that only one of them has:"; fi
      for line in "${all[@]}"; do is_fact "$line" && echo "  $line"; done
      note_unlock; return 0
    fi
    k=0; for (( i = 0; i < hits[0]; i++ )); do k=$((k + ${TALL[$i]:-1})); done
    cur=("${cur[@]:0:$k}" "${all[${hits[0]}]}" "${cur[@]:$((k + ${TALL[${hits[0]}]:-1}))}")      # the note that goes is one line from here on, so all of it goes, and undo brings all of it back
    if [ "$mode" = ask ] && own_line "${cur[$k]}" && ! own_asked "$answer" "$sid" "${cur[$k]}" "$topic"; then
      own_shown "${cur[$k]}"; echo "Not changed: the user told you this line, and in ask mode it changes only after their answer: \"$FT\" ($shown). $WHY"
      note_unlock; return 0
    fi
    clean_id "${CLAUDE_CODE_SESSION_ID:-$sid}"; line="$ID"
    if [ "$mode" = ask ] && [ -n "$replace" ] && ! own_line "${cur[$k]}" && ! { own_talk "$line" && own_request "${cur[$k]}" "$topic"; }; then      # a line Claude found needs no answer of its own, but the new one is a new fact, unless the user asks for the change
      local why="" WHY OK_OLD OK_JUST OK_YES OK_N OK_TALK OK_SAID OK_MSG
      [ -z "$line" ] || ok_read "$line"
      for i in "${!facts[@]}"; do ok_given "${facts[$i]}" "$line" || { why="$WHY"; break; }; done
      if [ -n "$why" ]; then
        for i in "${!facts[@]}"; do echo "Proposed: ${new[$i]#- } -> $shown (replacing the line containing \"$replace\")"; ok_proposed "${facts[$i]}" "$line"; done
        echo "Ask mode: nothing was written. $why"; note_unlock; return 0
      fi
    fi
  fi
  # --replace with words that another line of the file has already, as after a save: that line stays and the old one goes. Not where a told line would leave only a found one, nor for an edit on the notes page
  local twin=""
  if [ -n "$replace" ] && [ "$from" != "the notes page" ]; then
    shopt -s nocasematch
    for (( i = 0; i < ${#cur[@]}; i++ )); do
      [ "$i" != "$k" ] && is_fact "${cur[$i]}" || continue
      fact_text "${cur[$i]}"; [[ $FT == "${facts[0]}" ]] && { own_line "${cur[$i]}" || ! own_line "${cur[$k]}"; } && whole_from "${cur[@]:$i}" && twin="$FT"
    done
    shopt -u nocasematch
    [ -n "$twin" ] && { remove="$replace"; RNEW=(); [ -z "$with" ] || [ -z "$topic" ] || related_add "${name%.md}" "$with" "$twin"; }      # layer_notes keeps the words with the line that stays
  fi
  if [ -n "$remove" ]; then
    W=()
    for (( i = 0; i < ${#cur[@]}; i++ )); do [ "$i" = "$k" ] || W+=("${cur[$i]}"); done
    note_put "$f" "$shown" || { echo "Not changed: $shown could not be written."; note_unlock; return 1; }
    n="$NP_N"; HNEW=(); hist_load; HMAX=$((HMAX + 1)); old_line "${cur[$k]}"; hist_add remove "$k" 0 "${topic:-$f}" "$OLD" ""; hist_save
    printf '%s\n' "- $T $name: removed \"$OLD\"" >> "$LOG" 2>/dev/null
    fact_text "$OLD"
    echo "Removed: $FT -> $shown$([ "$n" = 0 ] && [ ! -e "$f" ] && echo ' (the file held nothing else and is gone)')${twin:+ (this one stays: $twin)}"
    layer_notes; track_write "$dir" tidy "" ""; note_unlock; return 0
  fi
  if [ ! -f "$f" ] && [ "$shown" != CLAUDE.local.md ]; then
    note_head "$name"; cur=("${HEADING[@]}")
  fi
  local whole AG=() UNSENT="" ABOVE="" FAR="" tree=""
  if [ ! -e "$f" ] && [ "$shown" = CLAUDE.local.md ]; then main_root "${f%/*}"; [ "$R" = "${f%/*}" ] || tree="$R"; agents_md "${f%/*}"; [ "${#AG[@]}" -gt 0 ] && cur=("${AG[@]}" ""); fi
  W=("${cur[@]}"); HNEW=(); hist_load; HMAX=$((HMAX + 1)); RNEW=()
  [ -n "$topic" ] || with=""      # a repo's own notes are always loaded there
  for line in "${new[@]}"; do
    fact_text "$line"; low="$FT"
    [ -z "$with" ] || related_add "${name%.md}" "$with" "$low"
    # already there, word for word?
    n=0; whole=""
    shopt -s nocasematch
    for (( i = 0; i < ${#W[@]}; i++ )); do
      if is_fact "${W[$i]}"; then fact_text "${W[$i]}"; [[ $FT == "$low" ]] && [ "$i" != "${k:-x}" ] && n=1 && whole_from "${W[@]:$i}" && whole="$FT"; fi
    done
    shopt -u nocasematch
    if [ "$n" = 1 ]; then said+=("Already saved, nothing written${RNEW[0]:+ but its related words}: $whole -> $shown"); [ "${#whole}" = "${#low}" ] || said+=("That note goes on after the words you gave. If they are to hold without the rest, run the command again with --replace \"<part of that note>\"."); continue; fi
    if [ -n "$replace" ]; then
      old_line "${W[$k]}"
      printf '%s\n' "- $T $name: replaced \"$OLD\" with \"$line\"${from:+ (from $from)}" >> "$LOG" 2>/dev/null
      fact_text "$OLD"; said+=("Saved: $low -> $shown (replaced: $FT)")
      hist_add replace "$k" 0 "${topic:-$f}" "$OLD" "$line"; [ -z "$topic" ] || sync_gone "$topic" "$OLD" "$line"
      ops=(1 "${W[$k]}" "$line"); W[$k]="$line"
    else
      hist_add add "${#W[@]}" 0 "${topic:-$f}" "" "$line"
      W+=("$line")
      printf '%s\n' "- $T $name: added \"$low\"${from:+ (from $from)}" >> "$LOG" 2>/dev/null
      said+=("Saved: $low -> $shown")
    fi
  done
  write_file "$f" "$FORM" || { echo "Not saved: $shown could not be written."; note_unlock; return 1; }
  n=0; for line in "${W[@]}"; do is_fact "$line" && n=$((n + 1)); done
  [ "${#HNEW[@]}" -gt 0 ] && { cur=("${W[@]}"); hist_save; W=("${cur[@]}"); [ -z "${IMP_N+x}" ] || echo "@$HMAX"; }      # mode_import reads the number and takes the line out
  layer_notes; MOVED_OUT=("${moved[@]}" "${MOVED_OUT[@]}")
  [ "${#ops[@]}" -gt 0 ] && track_write "$dir" "${ops[@]}"
  note_unlock
  # a topic that this save pushed out of the loaded notes: say where it is now, also in the Saved lines
  local mv
  for mv in "${MOVED_OUT[@]}"; do
    if [ "$shown" = "$SHOW/rules/$mv.md" ]; then
      for (( i = 0; i < ${#said[@]}; i++ )); do [[ ${said[$i]} != *"-> $SHOW/rules/$mv.md"* ]] || said[$i]="${said[$i]%"-> $SHOW/rules/$mv.md"*}-> $SHOW/self-improve/notes/$mv.md${said[$i]##*"-> $SHOW/rules/$mv.md"}"; done
      shown="$SHOW/self-improve/notes/$mv.md"
    fi
  done
  for line in "${said[@]}"; do echo "$line"; done; printf %s "$UNSENT"
  [ "${#AG[@]}" -gt 0 ] && echo "Say so in half a sentence: CLAUDE.local.md is new, and with one Claude Code no longer loads this repo's AGENTS.md by itself. Its first line, ${AG[*]}, loads it as before, but not in a session started in a subfolder or in a worktree inside the repo. In /config, Project instructions (instructionFiles): claude-md-and-agents-md loads it there too; that setting holds for all of the user's repos."
  [ -n "$ABOVE" ] && echo "Say so in one sentence: this repo now has a CLAUDE.local.md, and with one Claude Code no longer loads $ABOVE here. In /config, Project instructions (instructionFiles): claude-md-and-agents-md loads both; that setting holds for all of the user's repos."
  [ -n "$FAR" ] && echo "Say so in one sentence: this repo now has a CLAUDE.local.md, and with one Claude Code no longer loads $FAR in a session started there. In /config, Project instructions (instructionFiles): claude-md-and-agents-md loads both; that setting holds for all of the user's repos."
  [ -n "$tree" ] && echo "Say so in one sentence: this note is kept in this worktree and goes when the worktree is removed; a repo note saved in $tree itself stays."
  [ -n "$otherwise" ] && echo "$otherwise"
  for mv in "${MOVED_OUT[@]}"; do
    echo "Moved: $mv.md -> $SHOW/self-improve/notes/$mv.md. The notes that load in every session passed $LAYER_BUDGET characters, so this topic is now read only when a task is about it. Say so in one line of your reply and give this place, not the old one: a \`Saved:\` line printed earlier for $mv.md shows the old place, so where your reply repeats such a line, write it with the new place. A line \`pin: $mv\` in the settings keeps a topic loaded."
  done
  [ "$n" -gt "$cap" ] && echo "Note for your reply: $shown now holds $n notes, over the cap of $cap. Say so in the Saved line and mention the notes check."
  # the other notes in the file, so that a line the new fact contradicts is seen now and not next month
  local wrote=0
  for line in "${said[@]}"; do [[ $line == Saved:* ]] && wrote=1; done
  if [ "$wrote" = 1 ] && [ -z "$replace" ] && [ "$n" -gt "${#new[@]}" ] && [ "$n" -le 40 ]; then
    echo "The other notes in this file. If the new fact makes one of them untrue, run the command again with --replace \"<part of that line>\":"
    L=("${W[@]}"); whole_notes; for line in "${L[@]}"; do
      is_fact "$line" || continue
      low=0; for k in "${new[@]}"; do [ "$k" = "$line" ] && low=1; done
      [ "$low" = 0 ] && echo "  $line"
    done
  fi
  return 0
}
