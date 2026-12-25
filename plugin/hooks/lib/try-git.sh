# self-improve helper, one part: git and links in the copy of a project, for the trial of a new skill. si.sh loads it together with try.sh.

# A git folder can name others by their whole path: the .git file of a linked worktree or a submodule, the list of worktrees, core.worktree, a
# file it includes, a program it is set to start. Copied as they are they lead back to the real repository, and a commit in the copy lands there.
try_real() {  # does TEXT name the real folder of the project? Only where a path can begin, and up to its end or a /: with a project in /app, build/app/main is none
  local x on=1 at="(^|[[:space:]=:,;|&<>([{\`+]|//|-[A-Za-z])[\\\\\"'\`]*"; shopt -q nocasematch || on=0; shopt -s nocasematch
  for x in ${REAL[@]+"${REAL[@]}"}; do [ "${#x}" -gt 1 ] && [[ $1 =~ $at"$x"($|[^A-Za-z0-9._-]) ]] && { [ "$on" = 1 ] || shopt -u nocasematch; return 0; }; done
  [ "$on" = 1 ] || shopt -u nocasematch; return 1
}
try_inside() {  # try_inside FROM PATH -> IN: the folder that PATH, as a file in FROM names it, is in the copy; fails when it is outside. A path into the real project becomes the same one in the copy
  local p r; p="$(cd "$1" 2>/dev/null && cd "${2%/.git}" 2>/dev/null && pwd -P)"; r="$(cd "$R" 2>/dev/null && pwd -P)"; IN=""
  [ -n "$p" ] || return 1
  [[ $p/ == "$TRY_DIR/copy/"* ]] || { [ -z "$LOOK" ] && [ -n "$r" ] && [[ $p/ == "$r/"* ]] || return 1; p="$TRY_DIR/copy${p#"$r"}"; [ -d "$p" ] || return 1; }
  [[ $2 != */.git ]] || p="$p/.git"
  case "${OSTYPE:-}" in msys*|cygwin*) IN="$(cygpath -m "$p")" ;; *) IN="$p" ;; esac
}
try_loose() {  # nothing in the copy may lead out of it: links, and what git's own files name. First that is turned to the same place in the copy or taken away; then, when something was mended, all of it is looked at again. Fails when something still leads out, and then no step may run
  chmod -R u+rwX "$TRY_DIR/copy" 2>/dev/null; local LOOK="" DID=""; try_ways; [ -z "$DID" ] || LOOK=1; [ -z "$DID" ] || try_ways || { WHY="something in the copy would lead back out of it"; return 1; }
}
try_ways() {  # one round. Without LOOK it mends, and TRY_DIR/loose says when something of git was taken away: with "worktree" in it when only a worktree beside the project was meant. With LOOK it fails at the first thing that leads out
  local f d t k n l to IN copy="$TRY_DIR/copy"
  while IFS= read -r -d '' f; do
    t="$(readlink "$f")"; case "$t" in /*|[A-Za-z]:*) ;; *) t="$(cd "${f%/*}" 2>/dev/null && cd "$(dirname "$t")" 2>/dev/null && pwd -P)"; [[ $t/ == "$copy/"* ]] && continue ;; esac
    [ -z "$LOOK" ] || return 1
    DID=1; rm -f "$f" 2>/dev/null; TRY_GONE+=" ${f##*/}"
  done < <(find "$copy" -type l -print0 2>/dev/null)
  while IFS= read -r -d '' f; do
    [ -f "$f" ] || continue; d="${f%/*}"; t=""; IFS= read -r t < "$f"; t="${t%$'\r'}"
    case "${f##*/}" in [.]*) n=.git ;; [Cc][Oo][Nn]*) n=config ;; *) n=folder ;; esac      # a Mac and Windows take .GIT for .git
    [ "$n" = .git ] || [ -f "$d/HEAD" ] || continue
    case "$n" in
      .git) t="${t#gitdir: }" ;;
      config)
        l=(); while IFS= read -r -d '' k; do l+=("$k"); done < <(git config --file "$f" --list -z 2>/dev/null || printf '?\0')
        for k in "${l[@]+"${l[@]}"}"; do
          t="${k#*$'\n'}"; k="${k%%$'\n'*}"; to=""
          case "$k" in
            '?') ;;      # git cannot read the file
            core.worktree) if [ "$d" != "$copy/.git" ] && try_inside "$d" "$t"; then [ "$IN" = "$t" ] && continue; [[ $t == /* || $t == [A-Za-z]:* ]] || continue; to="$IN"; fi ;;
            include.*|includeif.*) ;;
            remote.*.url|remote.*.pushurl) [ "$t" != none: ] || continue; to=none: ;;
            *) try_real "$t" || continue ;;
          esac
          [ -z "$LOOK" ] || return 1
          DID=1; if [ -n "$to" ]; then git config --file "$f" --replace-all "$k" "$to" 2>/dev/null; continue; fi
          : > "$TRY_DIR/loose"; if [ "$k" = '?' ]; then printf '[core]\n\trepositoryformatversion = 0\n\tbare = false\n' > "$f"; else git config --file "$f" --unset-all "$k" 2>/dev/null; fi      # the least that makes a repository
        done
        continue ;;
    esac
    if try_inside "$d" "$t"; then
      [[ $t == /* || $t == [A-Za-z]:* ]] && [ "$t" != "$IN" ] || continue
      [ -z "$LOOK" ] || return 1
      DID=1; rm -f "$f"; if [ "$n" = .git ]; then printf 'gitdir: %s\n' "$IN" > "$f"; else printf '%s\n' "$IN" > "$f"; fi; continue
    fi
    [ -z "$LOOK" ] || return 1
    DID=1; if [ "$n" = .git ]; then rm -f "$f"; : > "$TRY_DIR/loose"
    else      # in the folder of a linked worktree: where the worktree is, and where the repository
      [ -e "$TRY_DIR/loose" ] || echo worktree > "$TRY_DIR/loose"; if [ "$d" = "$copy/.git" ]; then rm -f "$f"; else rm -rf "$d"; fi
    fi
  done < <(find "$copy" -type f \( -iname .git -o -iname config -o -iname config.worktree -o -iname gitdir -o -iname commondir \) -print0 2>/dev/null)
}
try_flat() {  # is a link that git tracks no link in the copy? Git makes plain files of them there, or a link could come back that leads out
  local l; while IFS= read -r -d '' l; do [[ $l == 120000* ]] && [ ! -L "$TRY_DIR/copy/${l#*$'\t'}" ] && return 0; done < <(git -C "$TRY_DIR/copy" ls-files -s -z 2>/dev/null); return 1
}
