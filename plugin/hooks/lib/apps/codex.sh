# self-improve helper, an app: Codex. What a new session there needs to start with the saved notes. agents.sh loads it.

app_set() {  # app_set COMMAND (as a JSON string) -> APP_NAME, APP_HOME (its folder), APP_FILE (its hooks file), APP_JSON (what goes in it), APP_STARTS (the starts that get the notes)
  APP_NAME=Codex; APP_HOME="${CODEX_HOME:-$H/.codex}"; APP_FILE="$APP_HOME/hooks.json"; APP_STARTS=" startup clear "
  APP_JSON="{\"hooks\":{\"SessionStart\":[{\"matcher\":\"^(startup|clear)\$\",\"hooks\":[{\"type\":\"command\",\"command\":$1,\"timeout\":10}]}]}}"
}
app_answer() { printf '{"hookSpecificOutput":{"hookEventName":"SessionStart","additionalContext":%s}}\n' "$1"; }      # the notes, a JSON string, in the form its hook expects
app_switched_on() {  # what is left for the user to do
  echo "One step is yours: Codex runs a new hook only after you approve it. Start Codex, type /hooks and approve the one that names agent-notes.sh."
  read_lines "$APP_HOME/config.toml"; local line off=0 own=0 re='^[[:space:]]*(codex_)?hooks[[:space:]]*=[[:space:]]*false' re2='^[[:space:]]*\[+hooks\.[A-Z]'
  for line in "${L[@]}"; do [[ $line =~ $re ]] && off=1; [[ $line =~ $re2 ]] && own=1; done
  [ "$off" = 1 ] && echo "Hooks are switched off in $APP_HOME/config.toml, so nothing runs until you switch them on there."
  [ "$own" = 1 ] && echo "You also have hooks in $APP_HOME/config.toml. Both run; Codex may show a warning at its start that hooks are kept in two places."
}
