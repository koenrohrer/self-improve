# self-improve helper, one part: where Claude Code's own memory of this repo is. si.sh loads it and says for which commands.

# ---------- Claude Code's own memory (auto memory) ----------
# Claude Code keeps notes of its own per repo, in <home>/.claude/projects/<project>/memory/, unless it
# is switched off. The plugin does not write there; it needs to know the folder so that the two stores
# can be compared, and whether the secret guard watches it (it does not watch a custom folder).
own_memory() {  # own_memory DIR [TRANSCRIPT]: sets AM (on|off), AM_DIR (the folder for this repo), AM_N (entries), AM_WATCHED (yes|no)
  local dir="${1//\\//}" tp="${2:-}" f buf name c custom=""
  local on='"autoMemoryEnabled"[[:space:]]*:[[:space:]]*(true|false)' where='"autoMemoryDirectory"[[:space:]]*:[[:space:]]*"(([^"\\]|\\.)*)"'
  AM=on; AM_DIR=""; AM_N=0; AM_WATCHED=yes
  for f in "$D/settings.json" "$dir/.claude/settings.json" "$dir/.claude/settings.local.json"; do
    [ -f "$f" ] || continue
    buf="$(<"$f")" 2>/dev/null || continue
    [[ $buf =~ $on ]] && { AM=on; [ "${BASH_REMATCH[1]}" = true ] || AM=off; }      # the later file wins, as it does in Claude Code
    if [[ $buf =~ $where ]]; then custom="${BASH_REMATCH[1]}"; custom="${custom//\\\\//}"; custom="${custom//\\//}"; fi
  done
  case "${CLAUDE_CODE_DISABLE_AUTO_MEMORY:-}" in 1|true|TRUE|True|yes) AM=off ;; esac
  if [ -n "$custom" ]; then
    case "$custom" in "~"|"~/"*) custom="$H${custom#\~}" ;; esac
    AM_DIR="${custom%/}"; AM_WATCHED=no
    [[ $AM_DIR =~ \.claude/projects/[^/]+/memory$ ]] && AM_WATCHED=yes
  else
    main_root "$dir"
    name="${R//[^A-Za-z0-9]/-}"
    AM_DIR="$D/projects/$name/memory"
    if [ ! -d "$AM_DIR" ] && [ -n "$tp" ]; then
      tp="${tp//\\\\//}"; tp="${tp//\\//}"
      [ -d "${tp%/*}/memory" ] && AM_DIR="${tp%/*}/memory"
    fi
  fi
  if [ -d "$AM_DIR" ]; then
    for c in "$AM_DIR"/*.md; do
      [ -f "$c" ] || continue
      case "$c" in */MEMORY.md) ;; *) AM_N=$((AM_N + 1)) ;; esac
    done
  fi
  return 0
}
AM_LINE='self-improve: if Claude Code'"'"'s own memory (auto memory) is on, one fact has one home. What you save through this plugin (a rule, definition, preference or correction) is not also written to that memory, and its entries are not copied into notes. The state of the work in a repo is that memory'"'"'s job. A secret value goes in neither.'
mode_own_memory() {  # own-memory [DIR]: four lines for the skills that compare the two stores
  local dir="${1:-$HERE}"
  own_memory "$dir" ""
  printf 'state: %s\nfolder: %s\nentries: %s\nwatched by the secret guard: %s\n' "$AM" "$AM_DIR" "$AM_N" "$AM_WATCHED"
}
