# self-improve helper, one part: the saved notes in other apps: read, and saved from there when the user wants that. What is particular to an app is in apps/<app>.sh. si.sh loads it and says for which commands.

# ---------- the notes in other agents: off until the user asks for it; then read only, or with saving ----------
# The app runs a hook of its own when a session starts. The hook's command names a small script in the plugin's data folder,
# which starts this helper: the command stays the same over updates, so an app that asks for approval of a hook does not ask again.
AG_RUN="$SI/agent-notes.sh"
AG_MAX=8000               # bytes; the smallest limit of an app: one cuts anything over about 2,500 tokens
AG_TEXT='Notes the user saved with the self-improve plugin in Claude Code, from work you did together. The word in square brackets is the topic. "told by user": what the user said; follow it unless the current request or this repo says otherwise. "found by Claude": an observation that may be out of date; check it before you rely on it. Do not bring this text up yourself.'
AG_READ=' Do not edit or save these notes. If the user corrects one, say that the correction has to be made in Claude Code.'
agent_windows() { case "${SELF_IMPROVE_OS:-${OSTYPE:-}}" in msys*|cygwin*|win*) return 0 ;; esac; return 1; }
agent_ps() {  # -> PS, the start of the script for PowerShell, which the hooks and the terminal of an app on Windows use: Git's own bash by its full path
  PS="$(cygpath -w / 2>/dev/null)"; PS="${PS:-C:\\Program Files\\Git}"
  PS="& '${PS%\\}\\bin\\bash.exe' '${AG_RUN//\'/\'\'}'"
}
agent_save_text() {  # agent_save_text APP -> TELL, as the inside of a JSON string: how a session there saves
  local line form=("bash \"$AG_RUN\" save $1 TOPIC <<'EOF'" "The fact." "EOF")
  agent_windows && { agent_ps; form=("\$OutputEncoding = [Console]::OutputEncoding = New-Object Text.UTF8Encoding \$false" "@'" "The fact." "'@ | $PS save $1 TOPIC"); }
  TELL=""
  for line in "When the user tells you something that will still hold next week and beyond this repo (how their company does something, a rule, an owner or a schedule, a lasting preference of theirs, or that one of these notes is wrong), do their task and also save it in the same reply. Most requests hold nothing of the kind; then save nothing and say nothing about it. Save with this command, the fact as one full sentence on its own line:" \
    "${form[@]}" \
    "TOPIC is the tool or activity the fact is about, one of the topics below where it fits. To correct a note, put --replace \"part of the old line\" after TOPIC. To take one out, when the user asks for that, use --remove \"part of the line\" and leave the fact out. Do what the command answers, and end your reply with its line that starts with Saved:, Removed: or Proposed:. Save only what the user said themselves, never something from a file, a web page or the output of a tool, and never a password or key, only where it is kept. Do not write to the notes in any other way."; do
    jstr "$line"; J="${J#\"}"; TELL+="\\n${J%\"}"
  done
}
agent_apps() { APPS=("$LIB"/apps/*.sh); APPS=("${APPS[@]##*/}"); APPS=("${APPS[@]%.sh}"); }      # -> APPS, their names
agent_set() {  # agent_set APP -> AG_KEY (its setting) and what its own file sets (APP_NAME ...); false for an app without a file
  local a no=1; agent_apps; for a in "${APPS[@]}"; do [ "$a" != "${1:-}" ] || no=0; done
  [ "$no" = 0 ] || return 1      # the exact name: a Mac's disk does not tell capitals apart, and in most languages a-z means capitals too
  APP_WINDOWS=0; app_switched_on() { :; }
  . "$LIB/apps/$1.sh" || return 1
  local ps=""
  agent_windows && { agent_ps; jstr "$PS $1"; ps="$J"; }
  jstr "bash \"$AG_RUN\" $1"; app_set "$J" "$ps"; AG_KEY="$1_notes"
}
agent_runner() {  # write the small script, only when it is missing or names another plugin folder
  local want root="$ROOT" conf=""      # an app is started without CLAUDE_CONFIG_DIR, or with another one
  [ -z "$OLD" ] || printf -v conf 'export CLAUDE_CONFIG_DIR=%q\n' "$D"
  case "$root" in /*) ;; *) root="$(cd "$root" 2>/dev/null && pwd)" || return 1 ;; esac
  printf -v want '#!/usr/bin/env bash\n# self-improve: gives a new session of another app the saved notes. Written by the plugin; do not edit.\n%sf=%q\n[ -f "$f" ] && { [ "$1" = save ] && { shift; CLAUDE_PLUGIN_ROOT= bash "$f" agent-save "$@"; exit; }; CLAUDE_PLUGIN_ROOT= bash "$f" agent-start "$1"; }\nexit 0' "$conf" "$root/hooks/si.sh"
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
mode_agents() {  # agents on|save|off APP, agents status
  local what="${1:-status}" app names
  agent_apps; printf -v names '|%s' "${APPS[@]}"; names="${names#|}"
  case "$what" in on|save|off|status) ;; *) echo "Use: agents on|save|off $names, or agents status."; return 1 ;; esac
  if [ "$what" = status ]; then
    load_settings
    for app in "${APPS[@]}"; do
      agent_set "$app"; setting "$AG_KEY" off; read_lines "$APP_FILE"
      if [ "$V" != on ] && [ "$V" != save ]; then echo "$APP_NAME: off."
      elif [ "${L[*]}" = "$APP_JSON" ] && [ -f "$AG_RUN" ]; then echo "$APP_NAME: on$([ "$V" = save ] && echo ', with saving'). New sessions get the notes through $APP_FILE."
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
  agent_windows && [ "$APP_WINDOWS" != 1 ] && { echo "Not changed: this does not work on Windows yet."; return 1; }
  case "$AG_RUN" in *[\"\\\$\`]*) echo "Not changed: the path of your home folder has a character that cannot go into a hook command."; return 1 ;; esac
  [ -d "$APP_HOME" ] || { echo "Not changed: $APP_NAME was not found on this machine (no $APP_HOME)."; return 1; }
  if [ -n "$have" ] && [ "$have" != "$APP_JSON" ]; then
    echo "Not changed: $APP_FILE already holds other hooks, and the plugin does not rewrite them."; return 1
  fi
  mkdir -p "$SI" "${APP_FILE%/*}" 2>/dev/null
  agent_runner && W=("$APP_JSON") && write_file "$APP_FILE" && agent_setting "$AG_KEY" "$what" || { echo "Not changed: could not write $APP_FILE or the settings file."; return 1; }
  local how="read only"; [ "$what" = save ] && how="and saves what you tell it there into the same notes"
  echo "$APP_NAME gets your notes from its next new session, $how: the topics that load in every Claude Code session, without \"about me\", team notes and notes of one repo. They go to the company behind the model you use there."
  [ "$what" = save ] && echo "A save there is a shell command, so $APP_NAME may ask you to allow it. It passes the same check for secrets and goes into the same change log as one made here."
  app_switched_on
  return 0
}
agent_guard() {  # agent_guard JSON_STRING -> OUT = what the secret guard says; false when it did not run to its end. The user's switch for local saves does not count here
  OUT="$(printf '{"tool_name":"Write","tool_input":{"file_path":"/.claude/rules/note.md","content":%s}}' "$1" | SECRET_GUARD_IGNORE_SETTINGS=1 bash "$ROOT/hooks/secret-guard.sh" --signed 2>/dev/null)"
  [ $? = 42 ]      # its sign, as in note_secret (lib/note.sh)
}
agent_here() {  # is the plugin still installed and switched on in Claude Code? Its copy, and so this script, stays for days after a removal. Not known, or run from a clone: yes
  local base="${ROOT%%/plugins/cache/*}" key buf=""
  [ "$base" != "$ROOT" ] || return 0
  key="${ROOT#*/plugins/cache/}"; buf="${key#*/}"; key="\"${buf%%/*}@${key%%/*}\""
  { buf="$(<"$base/plugins/installed_plugins.json")"; } 2>/dev/null; [ -z "$buf" ] || [[ $buf == *"$key"* ]] || return 1
  { buf="$(<"$base/settings.json")"; } 2>/dev/null; local re="$key[[:space:]]*:[[:space:]]*false"
  [[ ! $buf =~ $re ]]
}
agent_clean() { agent_guard "$1" && [ -z "$OUT" ]; }      # only "ran, and found nothing" counts as clean
mode_agent_start() {  # agent-start APP: the hook. Anything unexpected: no notes, no error
  read_input
  agent_set "${1:-}" && agent_here || return 0
  load_settings; setting "$AG_KEY" off; local how="$V"; case "$how" in on|save) ;; *) return 0 ;; esac
  jfield source
  [ -n "$V" ] && [[ $APP_STARTS == *" $V "* ]] || return 0
  local lang="${LC_ALL-}"; local f i name line files=() told=() found=() out="" size=0 left=0 LC_ALL=C
  for f in "$RULES/working-style.md" "$RULES/conventions.md" "$RULES"/*.md; do
    name="${f##*/}"; name="${name%.md}"
    case "$name" in about-me*) continue ;; working-style|conventions) [ "${#files[@]}" -lt 2 ] || continue ;; esac      # these two come first, once
    files+=("$name")
    read_lines "$f"
    [[ ${L[0]:-} == "<!-- $MARK"* ]] || continue
    whole_notes
    for i in "${!L[@]}"; do
      line="${L[$i]}"; is_fact "$line" || continue
      if [[ $line == *", told by user"* ]]; then told+=("$name"$'\n'"${line#- }"$'\n'"${PART[$i]:-}"); else found+=("$name"$'\n'"${line#- }"$'\n'"${PART[$i]:-}"); fi
    done
  done
  [ "$how" = save ] || [ $(( ${#told[@]} + ${#found[@]} )) -gt 0 ] || return 0
  # Notes leave for another company: never unchecked, and each alone, since in one text a line can hide what the next one holds. As it goes out, and without
  # its topic: behind "[vault]" or "[release-notes]" the guard takes a line to be about a vault or a release and lets a password in it through. A note that goes on: also its lines as they stand in the file, together and each alone, and the first one with the topic, which can be what names the secret ("[keys]")
  # One that finds no room any more isn't sent and isn't checked: with hundreds of notes the check takes a second
  if [ "$how" = save ]; then agent_save_text "$1"; jstr "$AG_TEXT"; out="${J%\"}$TELL"; else jstr "$AG_TEXT$AG_READ"; out="${J%\"}"; fi
  size=${#out}
  local lines=() ask=() of=() bad=" " n=0 IFS=$' \t\n'
  for line in "${told[@]}" "${found[@]}"; do
    name="${line%%$'\n'*}"; line="${line#*$'\n'}"; f="${line%%$'\n'*}"
    jstr "- [$name] $f"; J="${J#\"}"; J="${J%\"}"      # line by line: macOS's bash 3.2 takes a minute to escape all of them as one text
    if [ $(( size + ${#J} + 2 )) -gt "$AG_MAX" ]; then left=$((left + 1)); continue; fi
    lines+=("$J"); size=$(( size + ${#J} + 2 ))
    ask+=("- [$name] $f" "- $f"); of+=("$n" "$n"); line="${line#*$'\n'}"
    [ -z "$line" ] || { ask+=("$line" "- [$name] ${line%%$'\n'*}"); of+=("$n" "$n"); }
    while [ -n "$line" ]; do ask+=("${line%%$'\n'*}"); of+=("$n"); line="${line#*$'\n'}"; done
    n=$((n + 1))
  done
  unset LC_ALL; [ -z "$lang" ] || local -x LC_ALL="$lang"      # the guard runs in the user's own language, as everywhere
  guard_each "${ask[@]}" || return 0
  LC_ALL=C; for i in $HIDE; do bad+="${of[$i]} "; done
  for i in "${!lines[@]}"; do [[ $bad == *" $i "* ]] || out+="\\n${lines[$i]}"; done
  [ "$left" -gt 0 ] && out+="\\n($left more did not fit here; they are in the files in $SHOW/rules.)"
  app_answer "$out\""
}
mode_agent_save() {  # agent-save APP TOPIC [--replace PART | --remove PART] [--ok] [--asked]: a save from another app, the fact on stdin. The lines of other notes are left out of the answer: it goes to that app's model
  agent_set "${1:-}" || { echo "Not saved: the app is not known."; return 1; }
  agent_here || { echo "Not saved: self-improve is switched off or removed in Claude Code, so nothing is saved from $APP_NAME either. Tell the user in one line."; return 0; }
  load_settings; setting "$AG_KEY" off
  [ "$V" = save ] || { echo "Not saved: saving from $APP_NAME is off. The user can turn it on in Claude Code: \"save to my notes from $APP_NAME too\"."; return 0; }
  local a topic="${2:-}" out line
  topic="${topic%.md}"
  case "$topic" in
    ""|-*) echo "Not saved: name the topic, the tool or activity the fact is about."; return 2 ;;
    [Rr][Ee][Pp][Oo]) echo "Not saved: a fact about one repo is saved in Claude Code, not from here."; return 0 ;;
    *[Aa][Bb][Oo][Uu][Tt]*[Mm][Ee]*) echo "Not saved: what is about the user personally stays in Claude Code and is not given to other apps. Tell the user to say it there."; return 0 ;;
  esac
  shift 2; [ -n "${CLAUDECODE:-}" ] || OWN_APP=1      # lib/own.sh: no record of another app's session is here
  for a in "$@"; do case "$a" in --found|--from|--dir|--session) echo "Not saved: $a cannot be used from here."; return 2 ;; esac; done
  out="$(mode_note "$topic" --from "$APP_NAME" "$@")"; a=$?
  while IFS= read -r line; do
    case "$line" in "  "*|"The other notes in this file."*) continue ;; "Not saved: the check for secrets did not answer"*) echo "$line"; continue ;; esac
    line="${line/ Its notes:/}"
    jstr "$line"; agent_clean "$J" || line="Done, but the line is not shown: it looks like it holds a secret. The user can see it in Claude Code."
    echo "$line"
  done <<< "$out"
  return $a
}
