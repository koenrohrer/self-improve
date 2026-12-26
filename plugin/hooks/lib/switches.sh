# self-improve helper, one part: pause and resume, saving on or off for a repo, may CLAUDE.local.md be written. si.sh loads it and says for which commands.

# ---------- pause / resume / repo switches ----------
mode_pause() {  # mode_pause paused|resumed SESSION
  clean_id "${2:-}"
  if [ -z "$ID" ]; then echo "self-improve: no session id given, nothing written"; return 1; fi
  today
  mkdir -p "$SI/paused" 2>/dev/null
  # A pause waits (two seconds at most) for a note that is being written at this moment, and the note command looks
  # at the marker again once it holds the lock: so no note is written after this command has answered. When the
  # wait runs out (the other note is stuck), the pause still holds for everything that follows, and the answer
  # says that the note in progress may still be finished: it cannot be taken back from here.
  local held=0 rc=0
  if [ "$1" = paused ] && note_lock 20; then held=1; fi
  if printf '%s %s\n' "$1" "$T" > "$SI/paused/$ID" 2>/dev/null; then
    if [ "$1" != paused ]; then echo 'Saving resumed.'
    elif [ "$held" = 1 ]; then echo 'Saving paused for this session. Say "resume saving" to turn it back on.'
    else echo 'Saving paused for this session. A note that was being written at that moment may still be finished; nothing new is saved. Say "resume saving" to turn it back on.'; fi
  else
    echo "self-improve: could not write the pause marker"; rc=1
  fi
  [ "$held" = 1 ] && note_unlock
  return "$rc"
}

text_in() { [ -r "$1" ] && has_text "$1"; }      # has_text takes a file that cannot be read for one with text
mode_repo_notes() { # repo-notes [DIR]: may CLAUDE.local.md be written in this repo? Makes git ignore it. One line of output.
  # A fixed check with a fixed answer. Left to Claude, two git commands run together were misread
  # once ("git ls-files; git check-ignore" printed the name, and the file was taken for tracked).
  local dir="${1:-$HERE}" top excl last
  if ! command -v git > /dev/null 2>&1 || ! top=$(git -C "$dir" rev-parse --show-toplevel 2> /dev/null) || [ -z "$top" ]; then
    note_repo "$dir"
    echo "CLAUDE.local.md: OK to write. This folder is not a git repository, so there is nothing to ignore; write the file in $dir."
    return 0
  fi
  # A worktree inside the repo's main folder (.claude/worktrees/x) is thrown away with everything git ignores, and Claude Code loads the main folder's file there as well.
  main_root "$top"
  # Only where that file has text in it, or a CLAUDE.md lies in both folders: elsewhere a new one would end the loading of the AGENTS.md files in the repo, in its other worktrees too.
  if [[ $top == "$R"/* && ! -e $top/CLAUDE.local.md ]] && { text_in "$R/CLAUDE.local.md" || { text_in "$R/CLAUDE.md" && text_in "$top/CLAUDE.md"; }; }; then top="$R"; fi
  if git -C "$top" ls-files --error-unmatch CLAUDE.local.md > /dev/null 2>&1; then
    echo "CLAUDE.local.md: TRACKED. Git tracks this file in $top, so it is a repo file: do not write to it. Show the line and wait for the user's OK."
    return 0
  fi
  if git -C "$top" check-ignore -q CLAUDE.local.md 2> /dev/null; then
    note_repo "$top"
    echo "CLAUDE.local.md: OK to write. Git does not track it and already ignores it. The file is $top/CLAUDE.local.md."
    return 0
  fi
  excl=$(git -C "$top" rev-parse --git-path info/exclude 2> /dev/null)
  case "$excl" in /*|[A-Za-z]:*) ;; *) excl="$top/$excl" ;; esac
  mkdir -p "${excl%/*}" 2> /dev/null
  note_repo "$top"
  last=""; [ -s "$excl" ] && last=$(tail -c 1 "$excl" 2> /dev/null; printf x) && last=${last%x}
  if { [ -z "$last" ] || [ "$last" = $'\n' ] || printf '\n' >> "$excl"; } 2> /dev/null && printf '%s\n' "CLAUDE.local.md" >> "$excl" 2> /dev/null; then
    echo "CLAUDE.local.md: OK to write. Git does not track it; it is now ignored through $excl. The file is $top/CLAUDE.local.md."
  else
    echo "CLAUDE.local.md: OK to write, but the ignore line could not be added to $excl. Tell the user to add the line CLAUDE.local.md there. The file is $top/CLAUDE.local.md."
  fi
}

mode_repo() {  # mode_repo off|on [DIR]
  local dir="${2:-}"
  [ -n "$dir" ] && [ ! -d "$dir" ] && dir=""   # not a folder (a session id, say): the switch is for the repo the command runs in
  repo_root "$dir"
  load_settings
  norm "$R"; local want="$N" line keep=() found=0
  for line in "${SET[@]}"; do
    if [[ $line =~ $NO_SAVE ]]; then
      norm "${BASH_REMATCH[1]}"
      if [ "$N" = "$want" ]; then found=1; [ "$1" = on ] && continue; fi
    fi
    keep+=("$line")
  done
  [ "$1" = off ] && [ "$found" = 0 ] && keep+=("no_save: $R")
  mkdir -p "$SI" 2>/dev/null
  if { [ ! -e "$SETTINGS" ] || [ -r "$SETTINGS" ]; } && { for line in "${keep[@]}"; do printf '%s\n' "$line"; done; } > "$SETTINGS.tmp.$$" 2>/dev/null && mv -f "$SETTINGS.tmp.$$" "$SETTINGS" 2>/dev/null; then
    load_settings
    if [ "$1" = on ] && repo_off "$R"; then echo "Saving is still off in this repo ($R): it is switched off for $OFF_REPO, and this repo is in that folder. To switch it back on for all of that folder: repo-on \"$OFF_REPO\"."
    elif [ "$1" = off ]; then echo "Saving is off in this repo ($R). Say \"save in this repo again\" to undo."
    elif [ "$found" = 1 ]; then echo "Saving is back on in this repo ($R)."
    else echo "Saving was not off in this repo ($R)."; fi
  else
    rm -f "$SETTINGS.tmp.$$" 2>/dev/null
    echo "self-improve: could not write the settings file"; return 1
  fi
}
