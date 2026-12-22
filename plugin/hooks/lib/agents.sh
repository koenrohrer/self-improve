# self-improve helper, one part: the saved notes in other apps, read only. What is particular to an app is in apps/<app>.sh. si.sh loads it and says for which commands.

# ---------- the notes in other agents: read only, off until the user asks for it ----------
# The app runs a hook of its own when a session starts. The hook's command names a small script in the plugin's data folder,
# which starts this helper: the command stays the same over updates, so an app that asks for approval of a hook does not ask again.
AG_RUN="$SI/agent-notes.sh"
AG_MAX=8000               # bytes; the smallest limit of an app: one cuts anything over about 2,500 tokens
AG_TEXT='Notes the user saved with the self-improve plugin in Claude Code, for you to read only. The word in square brackets is the topic. "told by user": what the user said; follow it unless the current request or this repo says otherwise. "found by Claude": an observation that may be out of date; check it before you rely on it. Do not edit or save these notes. If the user corrects one, say that the correction has to be made in Claude Code. Do not bring this text up yourself.'
agent_apps() { APPS=("$LIB"/apps/*.sh); APPS=("${APPS[@]##*/}"); APPS=("${APPS[@]%.sh}"); }      # -> APPS, their names
agent_set() {  # agent_set APP -> AG_KEY (its setting) and what its own file sets (APP_NAME ...); false for an app without a file
  local a no=1; agent_apps; for a in "${APPS[@]}"; do [ "$a" != "${1:-}" ] || no=0; done
  [ "$no" = 0 ] || return 1      # the exact name: a Mac's disk does not tell capitals apart, and in most languages a-z means capitals too
  app_switched_on() { :; }
  . "$LIB/apps/$1.sh" || return 1
  jstr "bash \"$AG_RUN\" $1"; app_set "$J"; AG_KEY="$1_notes"
}
agent_runner() {  # write the small script, only when it is missing or names another plugin folder
  local want root="$ROOT"
  case "$root" in /*) ;; *) root="$(cd "$root" 2>/dev/null && pwd)" || return 1 ;; esac
  printf -v want '#!/usr/bin/env bash\n# self-improve: gives a new session of another app the saved notes. Written by the plugin; do not edit.\nf=%q\n[ -f "$f" ] && CLAUDE_PLUGIN_ROOT= bash "$f" agent-start "$1"\nexit 0' "$root/hooks/si.sh"
  read_lines "$AG_RUN"
  local IFS=$'\n'
  [ "${L[*]}" = "$want" ] && return 0
  W=("$want"); write_file "$AG_RUN"
}
agent_setting() {  # agent_setting KEY VALUE: one line of the settings file, the others stay
  local line done_it=0 re="^[[:space:]]*-?[[:space:]]*$1:"
  load_settings; W=()
  for line in "${SET[@]}"; do
    if [[ $line =~ $re ]]; then [ "$done_it" = 1 ] || W+=("$1: $2"); done_it=1; else W+=("$line"); fi
  done
  [ "$done_it" = 1 ] || W+=("$1: $2")
  write_file "$SETTINGS"
}
mode_agents() {  # agents on|off APP, agents status
  local what="${1:-status}" app names
  agent_apps; printf -v names '|%s' "${APPS[@]}"; names="${names#|}"
  case "$what" in on|off|status) ;; *) echo "Use: agents on|off $names, or agents status."; return 1 ;; esac
  if [ "$what" = status ]; then
    load_settings
    for app in "${APPS[@]}"; do
      agent_set "$app"; setting "$AG_KEY" off; read_lines "$APP_FILE"
      if [ "$V" != on ]; then echo "$APP_NAME: off."
      elif [ "${L[*]}" = "$APP_JSON" ] && [ -f "$AG_RUN" ]; then echo "$APP_NAME: on. New sessions get the notes through $APP_FILE."
      else echo "$APP_NAME: on in the settings, but $APP_FILE does not start the plugin's script. Turn it on again to repair it."; fi
    done
    return 0
  fi
  agent_set "${2:-}" || { echo "Not changed: name ${names//|/ or }."; return 1; }
  read_lines "$APP_FILE"; local have="${L[*]}"
  if [ "$what" = off ]; then
    [ -f "$SETTINGS" ] && { agent_setting "$AG_KEY" off || { echo "Not changed: could not write the settings file."; return 1; }; }
    if [ -n "$have" ] && [ "$have" = "$APP_JSON" ]; then rm -f "$APP_FILE" 2>/dev/null
    elif [[ $have == *"/agent-notes.sh"* ]]; then echo "$APP_FILE also holds other hooks, so it was left as it is; the plugin's line in it now does nothing."; fi
    echo "$APP_NAME no longer gets your notes: from its next new session. A session that is open keeps what it has."
    return 0
  fi
  case "${SELF_IMPROVE_OS:-${OSTYPE:-}}" in msys*|cygwin*|win*) echo "Not changed: this does not work on Windows yet."; return 1 ;; esac
  case "$AG_RUN" in *[\"\\\$\`]*) echo "Not changed: the path of your home folder has a character that cannot go into a hook command."; return 1 ;; esac
  [ -d "$APP_HOME" ] || { echo "Not changed: $APP_NAME was not found on this machine (no $APP_HOME)."; return 1; }
  if [ -n "$have" ] && [ "$have" != "$APP_JSON" ]; then
    echo "Not changed: $APP_FILE already holds other hooks, and the plugin does not rewrite them."; return 1
  fi
  mkdir -p "$SI" "${APP_FILE%/*}" 2>/dev/null
  agent_runner && W=("$APP_JSON") && write_file "$APP_FILE" && agent_setting "$AG_KEY" on || { echo "Not changed: could not write $APP_FILE or the settings file."; return 1; }
  echo "$APP_NAME gets your notes from its next new session, read only: the topics that load in every Claude Code session, without \"about me\", team notes and notes of one repo. They go to the company behind the model you use there."
  app_switched_on
  return 0
}
agent_guard() {  # agent_guard JSON_STRING -> OUT = what the secret guard says; false when it did not run to its end. The user's switch for local saves does not count here
  OUT="$(printf '{"tool_name":"Write","tool_input":{"file_path":"%s/rules/note.md","content":%s}}' "$D" "$1" | SECRET_GUARD_IGNORE_SETTINGS=1 bash "$ROOT/hooks/secret-guard.sh" 2>/dev/null)"
}
agent_clean() { agent_guard "$1" && [ -z "$OUT" ]; }      # only "ran, and found nothing" counts as clean
mode_agent_start() {  # agent-start APP: the hook. Anything unexpected: no notes, no error
  read_input
  agent_set "${1:-}" || return 0
  load_settings; setting "$AG_KEY" off; [ "$V" = on ] || return 0
  jfield source
  [ -n "$V" ] && [[ $APP_STARTS == *" $V "* ]] || return 0
  # Notes leave for another company: never unchecked. A guard that does not refuse this made-up token is not working, and then nothing is sent.
  agent_guard '"The token is gh''p_a1B2c3D4e5F6g7H8i9J0k1L2m3N4o5P6q7R8"' && [[ $OUT == *'"deny"'* ]] || return 0
  local f name line files=() told=() found=() all="" out="" size=0 left=0 LC_ALL=C
  for f in "$RULES/working-style.md" "$RULES/conventions.md" "$RULES"/*.md; do
    name="${f##*/}"; name="${name%.md}"
    case "$name" in about-me*) continue ;; working-style|conventions) [ "${#files[@]}" -lt 2 ] || continue ;; esac      # these two come first, once
    files+=("$name")
    read_lines "$f"
    [[ ${L[0]:-} == "<!-- $MARK"* ]] || continue
    for line in "${L[@]}"; do
      is_fact "$line" || continue
      if [[ $line == *", told by user"* ]]; then told+=("- [$name] ${line#- }"); else found+=("- [$name] ${line#- }"); fi
    done
  done
  [ $(( ${#told[@]} + ${#found[@]} )) -gt 0 ] || return 0
  local lines=() check=0 IFS=$' \t\n'
  for line in "${told[@]}" "${found[@]}"; do      # line by line: macOS's bash 3.2 takes a minute to escape all of them as one text
    jstr "$line"; J="${J#\"}"; lines+=("${J%\"}"); all+="${all:+\\n}${J%\"}"
  done
  agent_clean "\"$all\"" || check=1
  jstr "$AG_TEXT"; out="${J%\"}"; size=${#out}
  for line in "${lines[@]}"; do
    if [ $(( size + ${#line} + 2 )) -gt "$AG_MAX" ]; then left=$((left + 1)); continue; fi
    if [ "$check" = 1 ]; then agent_clean "\"$line\"" || continue; fi
    out+="\\n$line"; size=$(( size + ${#line} + 2 ))
  done
  [ "$left" -gt 0 ] && out+="\\n($left more did not fit here; they are in the files in ~/.claude/rules.)"
  app_answer "$out\""
}
