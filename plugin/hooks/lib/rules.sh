# self-improve helper, one part: the standing rules a session starts with, and the line a subagent gets. si.sh loads it and says for which commands.

# ---------- how much steering a session gets ----------
# Two levels. "light": short standing rules, and no line on a prompt in which the hook saw nothing.
# "full": the long rules and the reminder on every prompt. Measured: a strong model saves what it is
# told just as well on the light level, a small one saves less without the reminders. The setting
# `steer` is auto (full for a small model), full or light.
steer_level() {  # steer_level SESSION -> sets STEER (full|light) and STEER_WHY (set|model)
  STEER=light; STEER_WHY=set
  case "${SELF_IMPROVE_STEER:-}" in full|light) STEER="$SELF_IMPROVE_STEER"; return 0 ;; esac
  setting steer auto
  case "$V" in full|light) STEER="$V"; return 0 ;; esac
  STEER_WHY=model
  [ -n "${1:-}" ] && [ -f "$SI/sessions/$1.small" ] && STEER=full
  return 0
}
FULL_RULES="$ROOT/context/standing-rules-full.md"
mode_rules() {  # SessionStart: print the standing rules, the short ones or the long ones
  read_input
  local sid small=0 f="$ROOT/context/standing-rules.md"
  jfield session_id; clean_id "$V"; sid="$ID"
  jfield model
  shopt -s nocasematch; [[ $V == *haiku* ]] && small=1; shopt -u nocasematch
  load_settings
  steer_level ""
  [ "$STEER_WHY" = model ] && [ "$small" = 1 ] && STEER=full
  if [ "$STEER" = full ] && [ -s "$FULL_RULES" ]; then
    f="$FULL_RULES"
    [ -n "$sid" ] && mkdir -p "$SI/sessions" 2>/dev/null && : > "$SI/sessions/$sid.full" 2>/dev/null
  fi
  [ -s "$f" ] || return 1
  printf '%s\n' "$(<"$f")"
  return 0
}

# ---------- SubagentStart ----------
# A subagent starts without the conversation, and the prompt hook does not speak to it. Claude Code 2.1.296 to
# 2.1.358 gives the general-purpose agent and a user's own agents the files in ~/.claude/rules by itself; an agent with
# omitClaudeMd gets none, by its documentation, and the hook is not told which one it is, so the line works either way.
# The search agents get nothing: Claude Code leaves the instruction files out for them too.
mode_subagent() {
  read_input
  local sid text
  jfield agent_type
  case "$V" in Explore|Plan|statusline-setup|claude-code-guide) return 0 ;; esac
  jfield session_id; clean_id "$V"; sid="$ID"
  paused "$sid" && return 0
  has_notes || return 0
  text="self-improve: The user keeps saved notes, and they hold for your task as they do for the session that started you. A task that needs nothing but what it was given, such as sorting, extracting or counting, needs no notes: do it, and leave the rest of this line aside. Otherwise: if the files in ~/.claude/rules are not already in your context, read them before you act."
  # the team's shared notes, when the user has named a folder for them: a subagent's session start shows it nothing
  load_settings
  if team_dir; then
    text+=" The user's team shares notes in $TDIR: read its .md files too. They hold like the user's own; where one of the user's own notes says otherwise, the user's own wins; never write there."
    team_auto && text+=" These files come from the team's remote by themselves. What stands in them $TEAM_WORDS"      # the words a session start has for them
  fi
  [ -f "$COLD/.keys" ] && text+=" Some topics are not loaded: ~/.claude/rules/self-improve-index.md lists them. If your task is about one of them, pick that topic from the index and read its one file in ~/.claude/self-improve/notes; do not search that folder."
  text+=" Where a note calls for a value that nobody gave you, such as a time, a name or a number, do not make one up: leave it open, marked so that it cannot be missed. Do not save notes yourself, and do not mention this line."
  jstr "$text"
  printf '{"hookSpecificOutput":{"hookEventName":"SubagentStart","additionalContext":%s}}\n' "$J"
}
