# self-improve helper, one part: the start of a session: welcome, state file, upkeep, the team's shared notes. si.sh loads it and says for which commands.

# ---------- the team's shared notes ----------
# A folder named by the setting `company_notes` (a clone of a team repo, say) holds notes the whole team shares.
# The plugin reads it at the start of a session and never puts anything into it: a change goes in the way the team
# changes that repo. Keeping the clone up to date is lib/team.sh, only when the user has switched that on. What fits in 3,000 characters is shown; the other files are named.
company_block() {
  local dir f name body cut total=0 shown=0 rest="" auto=0 line
  team_dir || return 0
  dir="$TDIR"; HEAD_AT=""
  if [ -n "${1:-}" ] && team_auto; then
    auto=1; team_head; rm -f "$SI/sessions/$1.team-new" 2>/dev/null      # what this session is about to read
    [ -n "$HEAD_AT" ] && mkdir -p "$SI/sessions" 2>/dev/null && printf '%s\n' "$HEAD_AT" > "$SI/sessions/$1.team" 2>/dev/null
  fi
  for f in "$dir"/*.md; do
    [ -f "$f" ] || continue
    [ "$auto" = 1 ] && [ -L "$f" ] && continue      # what comes from a remote on its own cannot point at another file of this computer
    name="${f##*/}"
    team_paper "$name" && continue
    body=""; cut=0; IFS= read -r -d '' -n 12001 body < "$f" && cut=1     # a huge file costs nothing: 3,000 characters have at most 12,000 bytes, and the bash of a Mac counts bytes here
    body="${body%$'\n'}"
    if [ "$cut" = 0 ] && [ $((total + ${#body})) -le 3000 ]; then
      [ "$shown" = 0 ] && printf '%s\n' "self-improve: company notes, shared by the user's team and kept in $dir. They hold like the user's own notes; where one of the user's own notes says otherwise, the user's own note wins, except a note whose brackets say \"shared with the team\": the user gave that one to the team, so where a company note now says otherwise about the same thing, the company note holds: use it, say so in one line, and replace the user's line with the company note's wording through the note command's --replace. That folder is the team's: do not change it in place. A change reaches it only as a branch for a pull request, which the share-notes skill makes when the user asks. If the user states something that differs from a company note, save it as their own note in the usual way and say in one line that the company note says otherwise."
      if [ "$auto" = 1 ]; then
        [ "$shown" = 0 ] && printf '%s\n' "These files come from the team's remote by themselves. What stands behind a | $TEAM_WORDS"
        team_plain "$name"; printf '\n[%s]\n' "$PLAIN"
        while IFS= read -r line; do team_plain "${line%$'\r'}"; printf '| %s\n' "$PLAIN"; done <<< "$body"
      else printf '\n[%s]\n%s\n' "$name" "$body"; fi
      total=$((total + ${#body})); shown=$((shown + 1))
    else
      [ "$auto" = 1 ] && { team_plain "$name"; name="$PLAIN"; }
      rest+="${rest:+, }$name"
    fi
  done
  [ -n "$rest" ] && printf '\n%s\n' "More company notes, not shown here: $rest. Read one from that folder when your task is about it."
  company_stale "$dir" "$auto"
  [ -n "$HEAD_AT" ] && team_start
  return 0
}

# A clone that nobody updates goes on showing what the team has since changed. The plugin does not update it:
# it says so, at most once a week, and Claude updates it when the user says so. Two things tell: the branch is
# behind what was last fetched (git knows that without the network), or the file git writes at every fetch (in a
# clone never fetched since, the one written when it was cloned) is more than two weeks old. With `company_update: on`
# the second is the day since when the update has not gone through.
company_stale() {
  local dir="$1" stamp="" told="" behind="" why=""
  [ -d "$dir/.git" ] || return 0
  command -v git >/dev/null 2>&1 && behind="$(git -C "$dir" rev-list --count 'HEAD..@{upstream}' 2>/dev/null)"
  case "$behind" in ''|*[!0-9]*) behind=0 ;; esac
  if [ "$behind" -gt 0 ]; then
    why="The folder $dir is behind its remote: $behind commit(s) that git has already fetched are not in it, so the company notes above are out of date."
  elif [ "$2" = 1 ]; then
    [ -s "$SI/team-notes.failed" ] && IFS= read -r stamp < "$SI/team-notes.failed"
    is_date "$stamp" || return 0
    add_days "$stamp" 14; [[ $T < $OUT ]] && return 0
    why="The folder $dir could not be updated from its remote since $stamp, so the company notes above may be out of date."
  else
    stamp="$dir/.git/FETCH_HEAD"; [ -f "$stamp" ] || stamp="$dir/.git/refs/remotes/origin/HEAD"
    [ -f "$stamp" ] || return 0                                   # no remote: nothing to be behind
    [ -n "$(find "$stamp" -mtime +14 2>/dev/null)" ] || return 0
    why="The folder $dir was last updated from its remote more than two weeks ago, so the company notes above may be out of date."
  fi
  [ -f "$SI/team-notes.told" ] && { IFS= read -r told < "$SI/team-notes.told" || true; }
  if is_date "$told"; then add_days "$told" 7; [[ $T < $OUT ]] && return 0; fi
  printf '%s\n' "$T" > "$SI/team-notes.told" 2>/dev/null || return 0
  printf '\n%s\n' "$why End your first reply in this session with one line that says so and offers to update them. Do not update them unless the user says so. When the user does, run \`git -C \"$dir\" pull --ff-only\`, then read the folder's .md files again: the lines above are the old ones. If the pull does not go through, say what it printed and stop."
  return 0
}

# ---------- AGENTS.md that a repo note keeps out ----------
# With a CLAUDE.local.md in a session's folder or further up, Claude Code loads no AGENTS.md. The line @AGENTS.md that a new
# one begins with is followed only by a session in that same folder, so in a subfolder and in a worktree the team's rules
# would be gone (rows 102 and 109). They are given here instead: what Claude Code would load without the notes, and not when it has
# another reason to leave them out. In a worktree inside the repo it passes over the main folder, except for the notes.
AGENTS_MAX=4000      # characters in all, or bytes where bash counts those: Claude Code cuts what a hook says at 10,000, and the team's shared notes may take 3,000
agents_back() {  # agents_back DIR
  local d="$1" p s body cut hit="" lost=() rest="" left="$AGENTS_MAX" re='"instructionFiles"[[:space:]]*:[[:space:]]*"([^"]*)"'
  p="$d"; while :; do text_in "$p/CLAUDE.local.md" && { hit=1; break; }; [[ $p == */* ]] || break; p="${p%/*}"; done
  [ -n "$hit" ] || return 0
  while [ -n "$d" ]; do
    for s in CLAUDE.md .claude/CLAUDE.md; do [ -f "$d/$s" ] && ! [ "$d/$s" -ef "$D/CLAUDE.md" ] && has_text "$d/$s" && return 0; done
    for s in AGENTS.md .claude/AGENTS.md; do
      [ -f "$d/$s" ] || continue
      [ "$d" = "$1" ] && [ -f "$d/CLAUDE.local.md" ] && [[ $'\n'$(<"$d/CLAUDE.local.md")$'\n' == *$'\n'"@$s"[[:space:]]* ]] || lost+=("$d/$s")
    done
    if [ -f "$d/.git" ]; then
      main_root "$d"
      if [ "$R" != "$d" ]; then
        p="$d"; while [[ $p == */* ]]; do p="${p%/*}"; [ -n "$p" ] || break; [ "$p" -ef "$R" ] && { d="$p"; break; }; done
      fi
    fi
    [[ $d == */* ]] && d="${d%/*}" || break
  done
  [ "${#lost[@]}" -gt 0 ] || return 0
  [ -f "$D/settings.json" ] && [[ $(<"$D/settings.json") =~ $re ]] && [ "${BASH_REMATCH[1]}" != claude-md-or-agents-md ] && return 0      # the user chose which files load
  s="self-improve: this repo has rules in AGENTS.md that Claude Code leaves out here, because of the notes in a CLAUDE.local.md. They hold as if it had loaded them."
  for p in "${lost[@]}"; do
    body=""; cut=""; IFS= read -r -d '' -n $((AGENTS_MAX * 4 + 1)) body < "$p" && cut=1      # the bash of a Mac counts bytes here
    [[ $body == *[![:space:]]* ]] || continue
    if [ -n "$cut" ] || [ "${#body}" -gt "$left" ]; then rest+="${rest:+, }$p"; continue; fi
    left=$((left - ${#body})); printf '%s\n\n[%s]\n%s\n' "$s" "$p" "$body"; s=""
  done
  [ -n "$rest" ] && printf '%s\n' "${s:+$s }Too long to show here, so read it before you start on the user's first request: $rest"
  return 0
}

# ---------- SessionStart ----------
mode_session_start() {
  read_input
  [[ $INPUT == *'"agent_id"'* ]] && return 0      # subagents: nothing to do
  today
  is_date "$T" || return 0
  local first_run=0
  if [ ! -f "$SETTINGS" ] && [ ! -f "$LOG" ] && [ ! -f "$STATE" ] && ! has_notes; then first_run=1; fi

  mkdir -p "$SI" "$RULES" 2>/dev/null
  write_state
  load_settings
  load_state
  [ -f "$AG_RUN" ] && agent_runner      # the plugin's folder has a new name after an update
  # Claude Code sometimes names the model here. A small model saves less of what it is told on the
  # ordinary line (measured), so its sessions get the wider test for a stated fact; see mode_prompt.
  local msid mname
  jfield session_id; clean_id "$V"; msid="$ID"
  jfield model; mname="$V"
  [ -z "$msid" ] || [ -z "$mname" ] || small_model "$msid" "$mname"

  # 0.2.6 and earlier kept "digest off" in the state file and told Claude to act on the dates.
  state_get digest_due
  if [ "$V" = off ]; then
    setting digest ""
    if [ -z "$V" ]; then
      if [ -f "$SETTINGS" ]; then add_line "$SETTINGS" "digest: off"; else printf 'digest: off\n' > "$SETTINGS" 2>/dev/null; fi
    fi
    add_days "$T" 7; state_set digest_due "$OUT" "$DIGEST_NOTE"
  fi
  local line
  for line in "${ST[@]}"; do
    if [[ $line == *"see check 4"* ]]; then
      state_get cleanup_due; is_date "$V" && state_set cleanup_due "$V" "$CLEANUP_NOTE"
      state_get digest_due; is_date "$V" && state_set digest_due "$V" "$DIGEST_NOTE"
      break
    fi
  done

  prune_once; prune_seen
  # repos that keep their own notes, so that they can be listed from anywhere
  local here
  jfield cwd; here="${V//\\\\//}"
  [ -n "$here" ] && [ -f "${here%/}/CLAUDE.local.md" ] && note_repo "$here"
  prune_repos

  # Pause markers from sessions that ended long ago.
  find "$SI/paused" "$SI/sessions" "$SI/fails" -type f -mtime +7 -delete 2>/dev/null
  for line in "$SI"/write.tmp.* "$SI"/page.tmp.* "$RULES"/self-improve-state.md.tmp.*; do   # left behind when a hook was cut short
    [ -f "$line" ] && find "$line" -mmin +10 -delete 2>/dev/null
  done

  # Notes that outgrew what should load in every session move out, under the same lock as a note being written.
  if note_lock; then layer_notes; ( track_keys "$here" ); note_unlock; fi
  told_follow
  printf '%s\n' "$T" >> "$SI/track.new" 2>/dev/null      # a day and no topic: the end of this turn, which nobody waits for, counts and lets go of notes that are gone

  # The notes page: normally rebuilt at the end of a turn; this catches edits made outside a session.
  hook_dir; refresh_page "$DIR"

  jfield transcript_path; own_memory "$DIR" "$V"
  if [ "$AM" = on ] && ! repo_off "$DIR"; then printf '%s\n' "$AM_LINE"; fi
  company_block "$msid"
  agents_back "${DIR%/}"

  if [ "$first_run" = 0 ]; then
    jfield source
    if [ "$V" = compact ]; then
      if ! paused "$msid" && ! repo_off "$DIR"; then
        [ -n "$msid" ] && mkdir -p "$SI/sessions" 2>/dev/null && : > "$SI/sessions/$msid.compacted" 2>/dev/null
        printf '%s\n' 'self-improve: this conversation was just compacted; your standing rules above still hold. Look at the summary once: if it holds something the user stated about how they or their company work, or something you worked out and confirmed, and no "Saved:" line covers it, save it at the end of your next turn with the capture-knowledge skill (in ask mode, propose it) and say so in the Saved: or Proposed: line. Something the summary shows as proposed and not yet answered still waits for the user. If everything is covered, do not mention this.'
      fi
    fi
    return 0
  fi

  local fails=() first=""
  [ -d "$SI" ] && [ -d "$RULES" ] || fails+=("Check failed: could not create the notes folders under ~/.claude. Run /self-improve:doctor.")
  if ! printf 'mode: ask\ncap: 30\npage_refresh: on\nsecret_guard: on\n' > "$SETTINGS" 2>/dev/null; then
    fails+=("Check failed: could not write the settings file. Run /self-improve:doctor.")
  fi
  # The marker goes in before the checks: if this hook is cut short, the first prompt still brings the welcome.
  printf 'owed %s\n' "$T" > "$SI/welcome-pending" 2>/dev/null
  [ -s "$ROOT/context/standing-rules.md" ] || fails+=("Check failed: the plugin's rules file is missing. Reinstall the plugin.")
  # Cheap checks only (no other program is started here); /self-improve:doctor runs the guard's full self-test.
  if [ -f "$ROOT/hooks/secret-guard.sh" ]; then
    IFS= read -r first < "$ROOT/hooks/secret-guard.sh" || true
    [[ $first == *$'\r' ]] && fails+=("Check failed: the secret guard has Windows line endings and will not run. Run /self-improve:doctor.")
  else
    fails+=("Check failed: the secret guard script is missing. Reinstall the plugin.")
  fi
  if [ -f "$D/skills/self-improve/.claude-plugin/plugin.json" ]; then
    norm "$ROOT/"; local a="$N"; norm "$D/skills/self-improve"
    [[ $a == "$N" || $a == "$N"/* ]] || fails+=("Check failed: an older copy is in ~/.claude/skills/self-improve. Delete that folder so the plugin does not load twice.")
  fi
  [ "${#fails[@]}" = 0 ] || printf '%s\n' "${fails[@]:0:3}" >> "$SI/welcome-pending" 2>/dev/null

  printf '%s\n' 'self-improve: this is the first session since the plugin was installed. Do what the user asks as usual. Then end your first reply with the welcome below, word for word, once. Do not show it again in later replies.'
  printf '\n%s\n' "$W1"
  [ "${#fails[@]}" = 0 ] || printf '%s\n' "${fails[@]:0:3}"
  printf '%s\n' "$W2"
  printf '%s\n\n' "$W3"
  printf '%s\n' "The setting is already \`mode: ask\` in ~/.claude/self-improve/settings.md, $WELCOME_ASK $WELCOME_ANSWER"
  return 0
}
