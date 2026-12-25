# self-improve helper, one part: git in the copy of a project, for the trial of a new skill. si.sh loads it together with try.sh.

# A git folder can name others by their whole path: the .git file of a linked worktree or a submodule, the list of worktrees, core.worktree, a
# file it includes, a program it is set to start. Copied as they are they lead back to the real repository, and a commit in the copy lands there.
try_real() {  # does TEXT name the real folder of the project?
  local x; for x in ${REAL[@]+"${REAL[@]}"}; do [ "${#x}" -gt 1 ] && [[ $1 == *"$x"* ]] && return 0; done; return 1
}
try_inside() {  # try_inside FROM PATH -> IN: the folder that PATH, as a file in FROM names it, is in the copy; fails when it is outside. A path into the real project becomes the same one in the copy
  local p r; p="$(cd "$1" 2>/dev/null && cd "${2%/.git}" 2>/dev/null && pwd -P)"; r="$(cd "$R" 2>/dev/null && pwd -P)"; IN=""
  [ -n "$p" ] || return 1
  [[ $p/ == "$TRY_DIR/copy/"* ]] || { [ -n "$r" ] && [[ $p/ == "$r/"* ]] || return 1; p="$TRY_DIR/copy${p#"$r"}"; [ -d "$p" ] || return 1; }
  [[ $2 != */.git ]] || p="$p/.git"
  case "${OSTYPE:-}" in msys*|cygwin*) IN="$(cygpath -m "$p")" ;; *) IN="$p" ;; esac
}
try_loose() {  # no git folder of the copy may lead out of it: nested ones, submodules, worktrees and bare ones too. What cannot be turned to the same place in the copy is taken away, and TRY_DIR/loose says so: with "worktree" in it when only a worktree beside the project was meant
  local f d t k IN
  while IFS= read -r f; do
    [ -f "$f" ] || continue; d="${f%/*}"; t=""; IFS= read -r t < "$f"; t="${t%$'\r'}"
    case "${f##*/}" in
      .git)
        t="${t#gitdir: }"; if ! try_inside "$d" "$t"; then rm -f "$f"; : > "$TRY_DIR/loose"; elif [[ $t == /* || $t == [A-Za-z]:* ]]; then rm -f "$f"; printf 'gitdir: %s\n' "$IN" > "$f"; fi ;;
      gitdir|commondir)      # in the folder of a linked worktree: where the worktree is, and where the repository
        [ -f "$d/HEAD" ] || continue
        if ! try_inside "$d" "$t"; then [ -e "$TRY_DIR/loose" ] || echo worktree > "$TRY_DIR/loose"; case "$d" in "$TRY_DIR/copy/.git") rm -f "$f" ;; *) rm -rf "$d" ;; esac
        elif [[ $t == /* || $t == [A-Za-z]:* ]]; then printf '%s\n' "$IN" > "$f"; fi ;;
      *)
        [ -f "$d/HEAD" ] || continue
        while IFS= read -r k; do
          case "$k" in core.worktree) [ "$d" != "$TRY_DIR/copy/.git" ] && try_inside "$d" "$(git config --file "$f" core.worktree)" && { git config --file "$f" --replace-all core.worktree "$IN"; continue; } ;; include.*|includeif.*) ;; remote.*) continue ;; *) try_real "$(git config --file "$f" --get-all "$k" 2>/dev/null)" || continue ;; esac
          git config --file "$f" --unset-all "$k" 2>/dev/null; : > "$TRY_DIR/loose"
        done < <(git config --file "$f" --list --name-only 2>/dev/null | LC_ALL=C sort -u)
        # git cannot read the file, or something would not go: the least that makes a repository
        if ! k="$(git config --file "$f" --list --name-only 2>/dev/null)" || [[ $'\n'$k == *$'\ninclude'* ]]; then printf '[core]\n\trepositoryformatversion = 0\n\tbare = false\n' > "$f"; : > "$TRY_DIR/loose"; fi ;;
    esac
  done < <(find "$TRY_DIR/copy" -type f \( -name .git -o -name config -o -name config.worktree -o -name gitdir -o -name commondir \) 2>/dev/null)
}
