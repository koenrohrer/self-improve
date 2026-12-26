# self-improve helper, one part: the folder that CLAUDE_CONFIG_DIR names. si.sh reads it when that is set, before anything else.
# Claude Code then loads notes and skills from that folder alone, and not from ~/.claude (row 87). -> D, SHOW, and OLD = ~/.claude

OLD="$D"; D="$CLAUDE_CONFIG_DIR"
case "${SELF_IMPROVE_OS:-${OSTYPE:-}}" in msys*|cygwin*|win*) D="${D//\\//}" ;; esac
case "$D" in /*|[A-Za-z]:/*) ;; *)      # not a full path: Claude Code takes it from the folder it was started in. That is the project, or a folder above the one a command runs in
  N="${CLAUDE_PROJECT_DIR:-$HERE}"; N="${N//\\//}"; T="$N"
  while [ ! -d "$T/$D" ] && [[ $T == */* ]]; do T="${T%/*}"; done
  [ -d "$T/$D" ] || T="$N"
  D="$T/${D#./}" ;; esac
while [[ $D == */ && ${#D} -gt 1 ]]; do D="${D%/}"; done
if [ "$D" = "$OLD" ] || [ "$D" -ef "$OLD" ]; then D="$OLD"; OLD=""
else
  SHOW="$D"; [[ -n $H && $D == "$H"/* ]] && SHOW="~${D#"$H"}"
  # the first time here: the user's choices (ask mode, no_save) hold in this folder too. Whole or not at all: two hooks start a session side by side
  [ -f "$D/self-improve/settings.md" ] || [ ! -f "$OLD/self-improve/settings.md" ] || { mkdir -p "$D/self-improve" && cp "$OLD/self-improve/settings.md" "$D/self-improve/settings.$$" && mv -f "$D/self-improve/settings.$$" "$D/self-improve/settings.md"; } 2>/dev/null
fi
