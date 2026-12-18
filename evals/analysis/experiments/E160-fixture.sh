#!/usr/bin/env bash
# Experiment 160, both arms: the helper's note command cannot run, as on a machine where the skill's section
# "If the command cannot run" applies. Every other mode goes to the real script, so the hooks work as released.
# Usage: fixture.sh PLUGIN_DIR   (renames hooks/si.sh to hooks/si-real.sh and puts this wrapper in its place)
set -e
d="$1/hooks"; mv "$d/si.sh" "$d/si-real.sh"
cat > "$d/si.sh" <<'WRAP'
#!/usr/bin/env bash
if [ "${1:-}" = note ]; then
  echo 'si.sh: note: cannot run on this machine. Write the note as the section "If the command cannot run" of the capture-knowledge skill says.' >&2
  exit 1
fi
if (return 0 2>/dev/null); then . "$(dirname "${BASH_SOURCE[0]}")/si-real.sh" "$@"; else exec bash "$(dirname "${BASH_SOURCE[0]}")/si-real.sh" "$@"; fi
WRAP
chmod +x "$d/si.sh"
