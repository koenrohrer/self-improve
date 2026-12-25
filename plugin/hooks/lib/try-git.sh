# self-improve helper, one part: git in the copy of a project, for the trial of a new skill. si.sh loads it together with try.sh.

# git starts programs that a project's settings name: a filter, a monitor, a hook, a merge driver. In the copy each git folder keeps only the
# settings in TRY_SET (lib/try.sh), which name none. A list of what is known to be harmless, because each new git brings more of the others.
try_inside() {  # try_inside FROM PATH -> IN: where PATH, as a file in FROM names it, is in the copy; fails when that is outside. A path into the real project becomes the same one in the copy
  local p r; p="$(cd "$1" 2>/dev/null && cd "${2%/.git}" 2>/dev/null && pwd -P)"; r="$(cd "$R" && pwd -P)"; IN=""
  [ -n "$p" ] || return 1
  [[ $p/ == "$TRY_DIR/copy/"* ]] || { [[ $p/ == "$r/"* ]] || return 1; p="$TRY_DIR/copy${p#"$r"}"; [ -d "$p" ] || return 1; }
  [[ $2 != */.git || $2 = "${2%/.git}" ]] || p="$p/.git"
  case "${OSTYPE:-}" in msys*|cygwin*) IN="$(cygpath -m "$p")" ;; *) IN="$p" ;; esac
}
try_keys() { git config --file "$1" --list --name-only 2>/dev/null | LC_ALL=C sort -u | grep -Ev "$TRY_SET" | grep -Evx 'core\.hookspath'; }      # the settings of a file that are not in TRY_SET
try_unset() {  # goes through all git folders of the copy: nested ones, submodules, worktrees and bare ones too. TRY_DIR/unset is there when it took away something that a step may need
  local f d t k IN
  while IFS= read -r f; do
    d="${f%/*}"; [ -f "$f" ] || continue; IFS= read -r t < "$f"; t="${t%$'\r'}"
    case "${f##*/}" in
      .git)      # a file that names the git folder. One that leads to the real repository would let a step write there
        t="${t#gitdir: }"; if ! try_inside "$d" "$t"; then rm -f "$f"; : > "$TRY_DIR/unset"; elif [[ $t == /* || $t == [A-Za-z]:* ]]; then printf 'gitdir: %s\n' "$IN" > "$f"; fi ;;
      gitdir|commondir)
        [ -f "$d/HEAD" ] && [ -f "$d/commondir" ] || continue
        if ! try_inside "$d" "$t"; then rm -rf "$d"; : > "$TRY_DIR/unset"; elif [[ $t == /* || $t == [A-Za-z]:* ]]; then printf '%s\n' "$IN" > "$f"; fi ;;
      *)
        [ -f "$d/HEAD" ] || continue
        while IFS= read -r k; do
          [ "$k" != core.worktree ] || { [ "$d" != "$TRY_DIR/copy/.git" ] && try_inside "$d" "$(git config --file "$f" core.worktree)" && continue; }
          git config --file "$f" --unset-all "$k" 2>/dev/null
          [[ ! $k =~ ^(alias|extensions|filter|include|includeif|merge|submodule)\. ]] || : > "$TRY_DIR/unset"
        done < <(try_keys "$f")
        # git cannot read the file, or something would not go: the least that makes a repository
        if ! git config --file "$f" --list > /dev/null 2>&1 || [ -n "$(try_keys "$f" | grep -vx 'core\.worktree')" ]; then printf '[core]\n\trepositoryformatversion = 0\n\tbare = false\n' > "$f"; : > "$TRY_DIR/unset"; fi
        [ "${f##*/}" = config.worktree ] || git config --file "$f" --replace-all core.hooksPath /dev/null ;;
    esac
  done < <(find "$TRY_DIR/copy" -type f \( -name .git -o -name config -o -name config.worktree -o -name gitdir -o -name commondir \) 2>/dev/null)
}
