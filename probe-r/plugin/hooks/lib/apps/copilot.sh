# self-improve helper, an app: Copilot (its CLI, and its chat in VS Code). What a new session there needs to start with the saved notes. agents.sh loads it.

app_set() {  # app_set COMMAND PS_COMMAND (as JSON strings; the second, for PowerShell, only on Windows) -> APP_NAME, APP_HOME (its folder), APP_FILE (its hooks file), APP_JSON (what goes in it), APP_STARTS (the starts that get the notes)
  APP_NAME=Copilot; APP_HOME="${COPILOT_HOME:-$H/.copilot}"; APP_FILE="$APP_HOME/hooks/self-improve.json"; APP_STARTS=" new startup "
  local run="\"bash\":$1"; [ -n "$2" ] && run="\"powershell\":$2"
  APP_WINDOWS=1; APP_JSON="{\"version\":1,\"hooks\":{\"sessionStart\":[{\"type\":\"command\",$run,\"timeoutSec\":10}]}}"
}
app_answer() { printf '{"additionalContext":%s}\n' "$1"; }      # the notes, a JSON string, in the form its hook expects
