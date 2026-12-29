# self-improve helper, one part: the notes page: one HTML file with the notes in it. si.sh loads it and says for which commands.

# ---------- notes page ----------
jlines() {  # jlines [MAX] -> sets JL to a JSON array of the lines in L
  local i n=${#L[@]} out=""
  [ -n "${1:-}" ] && [ "$n" -gt "$1" ] && n=$1
  for (( i = 0; i < n; i++ )); do jstr "${L[$i]}"; out+="${out:+,}$J"; done
  JL="[$out]"
}
page_key() {  # page_key -> PKEY: what a text copied from the page has to carry, so that no other page can imitate one; made once, kept beside the page
  PKEY=""; [ -f "$SI/page.key" ] && IFS= read -r PKEY < "$SI/page.key"
  [[ $PKEY =~ ^[A-Za-z0-9]{24}$ ]] && return 0
  local LC_ALL=C c i
  PKEY=""
  for (( i = 0; i < 40 && ${#PKEY} < 24; i++ )); do c=""; IFS= read -r -d '' -n 64 c < /dev/urandom; PKEY+="${c//[^A-Za-z0-9]/}"; done 2>/dev/null
  PKEY="${PKEY:0:24}"
  [ "${#PKEY}" = 24 ] && (umask 077; printf '%s\n' "$PKEY" > "$SI/page.key") 2>/dev/null || PKEY=""      # no key: the page copies requests for Claude, as before
}
build_page() {  # build_page DIR -> writes the page; on failure sets PAGE_ERR and returns 1
  PAGE_ERR=""
  local dir="${1%/}" f name nj files="" skills="" repo="null" cap=30 gen="" logj json tmp rc line found=0
  [ -f "$TEMPLATE" ] || { PAGE_ERR="the page template is missing from the plugin"; return 1; }
  load_settings
  setting cap 30
  [[ $V =~ ^[0-9]{1,4}$ ]] && [ "$((10#$V))" -ge 5 ] && cap=$((10#$V))

  for f in "$RULES"/*.md "$COLD"/*.md; do
    [ -f "$f" ] || continue
    read_lines "$f"
    [ "${#L[@]}" -gt 0 ] || continue
    [[ ${L[0]} == *"$MARK"* ]] || continue
    whole_notes 1
    name="${f##*/}"; name="${name%.md}"
    jlines; jstr "$name"; nj="$J"; jstr "$f"
    files+="${files:+,}{\"name\":$nj,\"path\":$J,\"lines\":$JL}"
  done
  if [ -n "$dir" ] && [ -f "$dir/CLAUDE.local.md" ]; then
    read_lines "$dir/CLAUDE.local.md"; whole_notes
    jlines; jstr "${dir##*/}"; nj="$J"; jstr "$dir/CLAUDE.local.md"
    repo="{\"name\":\"this-repo\",\"folder\":$nj,\"path\":$J,\"lines\":$JL}"
  fi
  # notes kept in other repos (the folders in repos.list), so one page shows everything
  local others="" r rl=() shown=()
  [ "$repo" = null ] || shown=("$dir/CLAUDE.local.md")
  if [ -f "$SI/repos.list" ]; then
    read_lines "$SI/repos.list"; rl=("${L[@]}")
    for r in "${rl[@]}"; do
      r="${r%/}"
      [ -n "$r" ] && [ -f "$r/CLAUDE.local.md" ] || continue
      [ "$repo" != null ] && [ "$r/CLAUDE.local.md" -ef "$dir/CLAUDE.local.md" ] && continue      # the current one, perhaps by another way to it
      read_lines "$r/CLAUDE.local.md"; whole_notes
      found=0; for line in "${L[@]}"; do is_fact "$line" && { found=1; break; }; done
      [ "$found" = 1 ] || continue                       # only the user's own text in that file
      shown+=("$r/CLAUDE.local.md")
      jlines; jstr "${r##*/}"; nj="$J"; jstr "$r/CLAUDE.local.md"
      others+="${others:+,}{\"name\":$nj,\"path\":$J,\"lines\":$JL}"
    done
  fi
  # what the home screen shows: mode, the two dates, workflows seen once
  local mode dig cdue ddue oncej
  setting mode auto; jstr "$V"; mode="$J"
  setting digest on; jstr "$V"; dig="$J"
  load_state
  state_get cleanup_due; jstr "$V"; cdue="$J"
  state_get digest_due; jstr "$V"; ddue="$J"
  L=("${ONCE[@]}"); jlines; oncej="$JL"
  for f in "$D"/skills/*/SKILL.md; do     # personal skills; a folder with .claude-plugin inside is a plugin
    [ -f "$f" ] || continue
    [ -d "${f%/SKILL.md}/.claude-plugin" ] && continue
    read_lines "$f"
    name="${f%/SKILL.md}"; name="${name##*/}"
    jlines 25; jstr "$name"; nj="$J"; jstr "$f"
    skills+="${skills:+,}{\"name\":$nj,\"path\":$J,\"lines\":$JL}"
  done
  read_lines "$LOG"; jlines; logj="$JL"
  printf -v gen '%(%Y-%m-%d %H:%M)T' -1 2>/dev/null
  [[ $gen == [0-9][0-9][0-9][0-9]-* ]] || gen="$(date '+%Y-%m-%d %H:%M' 2>/dev/null)"
  # an id for this build; the stamp file beside the page carries the same id, and an open page asks for it
  # every few seconds to learn that a newer page has been written
  local bid=""
  printf -v bid '%(%s)T' -1 2>/dev/null
  [[ $bid == *[!0-9]* ]] && bid=""      # the bash of a Mac does not know this format and leaves the text of an earlier printf here
  bid="${bid:-0}-$RANDOM$RANDOM"
  # Claude Code's own memory for this repo: the name, kind and description of each entry, to be seen next to the notes
  local ownj="" own=() bare=() of ol oname odesc otype ok_=0 omore=0 joined
  own_memory "$dir" ""
  if [ "$AM" = on ] && [ "$AM_N" -gt 0 ]; then
    for of in "$AM_DIR"/*.md; do
      [ -f "$of" ] || continue
      case "$of" in */MEMORY.md) continue ;; esac
      ok_=$((ok_ + 1)); if [ "$ok_" -gt 12 ]; then omore=$((omore + 1)); continue; fi
      oname="${of##*/}"; oname="${oname%.md}"; odesc=""; otype=""
      read_lines "$of"
      for ol in "${L[@]:0:8}"; do
        case "$ol" in
          name:*)        oname="${ol#name:}"; oname="${oname#"${oname%%[![:space:]]*}"}" ;;
          description:*) odesc="${ol#description:}"; odesc="${odesc#"${odesc%%[![:space:]]*}"}" ;;
          type:*)        otype="${ol#type:}"; otype="${otype#"${otype%%[![:space:]]*}"}" ;;
        esac
      done
      [ "${#odesc}" -gt 160 ] && odesc="${odesc:0:160}..."
      own+=("$oname${otype:+ ($otype)}${odesc:+: $odesc}"); bare+=("$odesc")      # checked without its name too: behind "request-id" the guard takes a line to be about an id
    done
    printf -v joined '%s\n' "${own[@]}" "${bare[@]}"
    if unproven "$joined"; then
      for (( ok_ = 0; ok_ < ${#own[@]}; ok_++ )); do { unproven "${own[$ok_]}" || unproven "${bare[$ok_]}"; } && own[$ok_]="(an entry that looks like it holds a secret is not shown)"; done
    fi
    [ "$omore" -gt 0 ] && own+=("and $omore more")
    for ol in "${own[@]}"; do jstr "$ol"; ownj+="${ownj:+,}$J"; done
  fi
  # for editing on the page: the changes that can be taken back, and what came of the edits pasted so far
  local histj donej hl=()
  read_lines "$SI/page-edits.done"; jlines; donej="$JL"
  read_lines "$HIST"; for line in "${L[@]}"; do case "$line" in [-+@]*) hl+=("$line") ;; esac; done
  L=("${hl[@]}"); jlines; histj="$JL"
  [ -d "$SI" ] || mkdir -p "$SI" 2>/dev/null
  page_key
  jstr "$gen"; nj="$J"; jstr "$LOG"
  json="{\"key\":\"$PKEY\",\"history\":$histj,\"edits\":$donej,\"own\":[$ownj],\"build\":\"$bid\",\"generated\":$nj,\"cap\":$cap,\"files\":[$files],\"repo\":$repo,\"repos\":[$others],\"log\":$logj,\"logPath\":$J,\"skills\":[$skills],\"mode\":$mode,\"digest\":$dig,\"cleanupDue\":$cdue,\"digestDue\":$ddue,\"once\":$oncej}"

  found=0
  tmp="$SI/page.tmp.$$"; (umask 077; : > "$tmp") 2>/dev/null      # the page has the key in it: for this user only
  {
    {   # copy the template line by line; the data goes into the one line that holds the placeholder
      while IFS= read -r line || [ -n "$line" ]; do
        if [ "$found" = 0 ] && [ "${#line}" -lt 400 ] && [[ $line == *__DATA__* ]]; then
          found=1; printf '%s%s%s\n' "${line%%__DATA__*}" "$json" "${line#*__DATA__}"
        else printf '%s\n' "$line"; fi
      done < "$TEMPLATE"
    } > "$tmp"
  } 2>/dev/null
  rc=$?
  if [ "$rc" = 0 ] && [ "$found" = 1 ]; then mv -f "$tmp" "$PAGE" 2>/dev/null; rc=$?
  elif [ "$rc" = 0 ]; then rc=2; fi
  [ -e "$tmp" ] && rm -f "$tmp" 2>/dev/null
  if [ "$rc" = 2 ]; then PAGE_ERR="the page template has no place for the data"; return 1; fi
  if [ "$rc" != 0 ]; then PAGE_ERR="could not write $PAGE"; return 1; fi
  printf '%s\n' "$dir" ${shown[@]+"${shown[@]}"} > "$SI/notes.dir" 2>/dev/null     # which folder's repo notes the page shows; behind it the repos' files that are on it
  printf 'window.siStamp&&window.siStamp("%s");\n' "$bid" > "$SI/notes.stamp.js" 2>/dev/null
  return 0
}
page_stale() {  # page_stale DIR -> true when something the page shows is newer than it
  local dir="${1%/}" f built=""
  for f in "$RULES" "$D/skills" "$RULES"/*.md "$COLD" "$COLD"/*.md "$LOG" "$SETTINGS" "$D"/skills/*/SKILL.md "$dir/CLAUDE.local.md" "$TEMPLATE" "$SI/repos.list" "$SI/page-edits.done"; do
    [[ $f == */SKILL.md ]] && [ -d "${f%/SKILL.md}/.claude-plugin" ] && continue  # a plugin, not a personal skill
    [ -e "$f" ] && newer "$f" "$PAGE" && return 0
  done
  if [ -f "$SI/repos.list" ]; then                              # notes in the other repos the page lists
    read_lines "$SI/repos.list"
    for f in "${L[@]}"; do [ -f "${f%/}/CLAUDE.local.md" ] && newer "${f%/}/CLAUDE.local.md" "$PAGE" && return 0; done
  fi
  read_lines "$SI/notes.dir"; for f in "${L[@]:1}"; do [ -f "$f" ] || return 0; done      # one that it shows is gone
  if [ -n "$dir" ] && [ -f "$dir/CLAUDE.local.md" ]; then      # the page shows another folder's repo notes
    [ -f "$SI/notes.dir" ] && IFS= read -r built < "$SI/notes.dir"
    [ "${built%$'\r'}" != "$dir" ] && return 0
  fi
  own_memory "$dir" ""                                         # Claude Code's own memory, listed on the page
  if [ "$AM" = on ] && [ -d "$AM_DIR" ]; then
    for f in "$AM_DIR" "$AM_DIR"/*.md; do [ -e "$f" ] && newer "$f" "$PAGE" && return 0; done
  fi
  return 1
}
refresh_page() {  # refresh_page DIR: rebuild quietly when needed; never complains
  [ -f "$PAGE" ] || return 0
  load_settings
  setting page_refresh on
  [ "$V" = off ] && [ -s "$PAGE" ] && return 0      # an empty one is what forget in lib/history.sh leaves when a secret goes
  { [ ! -s "$PAGE" ] || page_stale "$1"; } && build_page "$1"
  return 0
}

mode_page() {  # mode_page [--open] [DIR]
  local open=0 dir
  if [ "${1:-}" = "--open" ]; then open=1; shift; fi
  dir="${1:-$HERE}"; dir="${dir//\\//}"
  if ! build_page "$dir"; then echo "Notes page could not be built: $PAGE_ERR"; return 0; fi
  echo "Notes page: $PAGE"
  [ "$open" = 1 ] || return 0
  case "${SELF_IMPROVE_OS:-${OSTYPE:-}}" in
    msys*|cygwin*|win*)
      local w="$PAGE"
      command -v cygpath >/dev/null 2>&1 && w="$(cygpath -w "$PAGE" 2>/dev/null || printf '%s' "$PAGE")"
      explorer.exe "$w" >/dev/null 2>&1      # its exit code says nothing, so nothing is reported
      ;;
    darwin*) open "$PAGE" >/dev/null 2>&1 || echo "Could not open it automatically." ;;
    *) if command -v xdg-open >/dev/null 2>&1; then xdg-open "$PAGE" >/dev/null 2>&1 || echo "Could not open it automatically."
       else echo "Could not open it automatically."; fi ;;
  esac
  return 0
}
