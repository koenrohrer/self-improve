# self-improve helper, one part: what the sync between computers (lib/sync.sh) does with git. si.sh loads it together with that part.

# ---------- git in a folder that others can write to ----------
# Git runs commands that a repo's settings, hooks and attributes name. Here it runs none of them, neither the clone's nor those of a remote on this computer.
sync_ask() { git -C "$FOLDER" -c core.fsmonitor=false -c core.hooksPath=/dev/null "$@" 2>/dev/null; }      # what git knows about the user's folder
sync_safe() {  # sync_safe [REPO]: the clone (or that repo) has only settings of its own that cannot name a command, an option or another address; if not, ODDKEY is the first one
  local k n=0; ODDKEY=""
  while IFS= read -r k; do
    n=1
    case "$k" in
      core.repositoryformatversion|core.filemode|core.bare|core.logallrefupdates|core.ignorecase|core.precomposeunicode|core.symlinks|core.autocrlf|core.eol|core.safecrlf|core.longpaths|core.hidedotfiles|extensions.objectformat|extensions.refstorage) ;;
      remote.*.url|remote.*.pushurl|remote.*.fetch|remote.*.tagopt|remote.*.gh-resolved|branch.*.remote|branch.*.merge|branch.*.rebase|branch.*.vscode-merge-base|user.name|user.email|user.signingkey) ;;
      credential.username|credential.*.username|pull.rebase|pull.ff|push.default|fetch.prune|gc.auto|gc.autodetach|gc.pruneexpire|maintenance.auto|maintenance.strategy|submodule.active|core.sharedrepository|receive.deny*|receive.fsckobjects) ;;
      *) ODDKEY="${k%%.*}.${k##*.}"; return 1 ;;
    esac
  done < <(sync_ask ${1:+"--git-dir=$1"} config --local --includes --name-only --list)
  [ "$n" = 1 ]
}
sync_wait() {  # sync_wait PID: until it is done, 30 seconds at most, then 124
  local t=$SECONDS
  while kill -0 "$1" 2>/dev/null; do
    [ "$((SECONDS - t))" -le "${SELF_IMPROVE_SYNC_WAIT:-30}" ] || { sync_stop "$1"; wait "$1" 2>/dev/null; return 124; }
    sleep 0.05 2>/dev/null || sleep 1
  done
  wait "$1" 2>/dev/null
}
sync_git() {  # sync_git ARGS...: git in the user's folder. What it says goes to a file only: a remote's address can hold a password
  local ssh
  sync_safe || return 1
  ssh="${GIT_SSH_COMMAND:-$(sync_ask config core.sshCommand)}"
  env LC_ALL=C GIT_TERMINAL_PROMPT=0 GIT_ASKPASS=true SSH_ASKPASS=true SSH_ASKPASS_REQUIRE=force GCM_INTERACTIVE=never "GIT_SSH_COMMAND=${ssh:-ssh -o BatchMode=yes -o ConnectTimeout=15 -o ServerAliveInterval=15}" "${GENV[@]}" \
    git -C "$FOLDER" -c core.fsmonitor=false -c core.hooksPath=/dev/null -c core.symlinks=false -c protocol.ext.allow=never \
    -c user.name=self-improve -c user.email=self-improve@localhost -c commit.gpgsign=false -c http.lowSpeedLimit=1 -c http.lowSpeedTime="${SELF_IMPROVE_SYNC_WAIT:-30}" "${GOPT[@]}" "$@" < /dev/null > "$SY/git.out" 2>&1 &
  sync_wait $!
}
sync_attr() {  # how git treats the files of the sync, in the clone's own list: that one goes before whatever the repo says of them, an encoding or a filter
  local f line='self-improve-sync/*.txt -text !eol !ident !filter !working-tree-encoding merge=union'
  f="$(sync_ask rev-parse --git-path info/attributes)" && [ -n "$f" ] || return 1
  case "$f" in /*|[A-Za-z]:*) ;; *) f="$FOLDER/$f" ;; esac
  [ ! -L "$f" ] || return 1
  grep -qxF -- "$line" "$f" 2>/dev/null || { mkdir -p "${f%/*}" && printf '%s\n' "$line" >> "$f"; } 2>/dev/null
}
sync_local() { [[ $1 == file:* || $1 =~ ^[A-Za-z]:[/\\] || ! $1 =~ ^[^/]*: ]] || [[ ${OSTYPE:-} =~ ^(msys|cygwin) && $1 =~ ^[A-Za-z]: ]]; }      # another folder on this computer, by git's own rule
sync_near() {  # sync_near ADDRESS: a repo on this computer that a push would open runs what its settings name, here. So all that git could mean by the address are looked at, and there has to be one. False with ODDKEY
  local p="$1" d n=1; ODDKEY=""
  [[ ! ${OSTYPE:-} =~ ^(msys|cygwin) ]] || p="${p//\\//}"
  case "$p" in "~"*|file:*%*) return 1 ;; file:///[A-Za-z]:/*) p="${p#file:///}" ;; file:///*) p="${p#file://}" ;; esac
  for d in "$p/.git" "$p" "$p.git/.git" "$p.git"; do
    sync_ask "--git-dir=$d" rev-parse --git-dir > /dev/null || continue
    sync_safe "$d" && n=0 || return 1
  done
  return "$n"
}
sync_hidden() {  # sync_hidden ADDRESS: GitHub itself says that this repo is private. In a cloud container the network signs in to GitHub by itself, so a pull without a name or password gets an answer for a private repo too.
  # Only these words of GitHub's own count, about this very repo and at the top of its answer; without them it stays public
  local at out ok=1 re='^[[:space:]]*\{[^{}]*"full_name":[[:space:]]*"([^"]*)",[[:space:]]*"private":[[:space:]]*true,'
  [[ $1 =~ ^https://github\.com/([A-Za-z0-9_-]+/[A-Za-z0-9_.-]+)$ ]] || return 1
  at="${BASH_REMATCH[1]%.git}"
  out="$(HOME="$SY" curl -q -s --max-time 10 --max-filesize 1000000 --proto =https "https://api.github.com/repos/$at" 2>/dev/null < /dev/null)" || return 1
  [[ $out =~ $re ]] || return 1
  shopt -s nocasematch; [[ ${BASH_REMATCH[1]} != "$at" ]] || ok=0; shopt -u nocasematch
  return "$ok"
}
sync_public() {  # true when the remote lets anyone in: the same address is pulled from without a name, a password or the user's settings, and nothing is kept. 2: could not be found out
  local u="$URL" rc host no=1
  ! sync_local "$u" || return 1
  case "$u" in
    git://*) return 0 ;;
    http://*|https://*|ssh://*) [[ $u =~ ^([a-z]+)://([^/@]*@)?([^/]*)(/.*)$ ]] || return 2
      host="${BASH_REMATCH[3]}"
      if [ "${BASH_REMATCH[1]}" = ssh ]; then u="https://${host%:*}${BASH_REMATCH[4]}"; no=2; else u="${BASH_REMATCH[1]}://$host${BASH_REMATCH[4]}"; fi ;;
    *://*) return 2 ;;
    *:*) u="${u#*@}"; u="https://${u%%:*}/${u#*:}"; no=2 ;;
    *) return 1 ;;
  esac
  # an address for ssh says nothing about the one for https, but on these three, and in its plain form: any other "no" is no answer
  [[ ! $u =~ ^https://(github\.com|gitlab\.com|bitbucket\.org)(/[A-Za-z0-9_-][A-Za-z0-9_.-]*){2,}$ ]] || no=1
  local GENV=("HOME=$SY" "XDG_CONFIG_HOME=$SY" GIT_CONFIG_GLOBAL=/dev/null) GOPT=(-c credential.helper= -c http.extraHeader=)
  sync_git pull -q --dry-run --no-rebase --no-recurse-submodules "$u" HEAD; rc=$?
  read_lines "$SY/git.out"
  if [ "$rc" = 0 ] || [[ ${L[*]} == *"find remote ref"* ]]; then ! sync_hidden "$u" || return 1; return 0; fi
  case "${L[*]}" in *"could not read Username"*|*"Authentication failed"*|*"terminal prompts disabled"*|*"not found"*|*"error: 403"*|*"error: 401"*) return "$no" ;; esac
  return 2
}
sync_folder() {  # sync_folder PATH [new] -> FOLDER, SHARE; REMOTE, THERE, URL when it is a git clone with a remote; false with PROBLEM set.
  # What the folder is gets settled when the user names it ("new") and is kept in sync/where: git is never started in a folder that has turned into a clone since, or whose remote is another one
  local x branch where near
  FOLDER="${1//\\//}"; case "$FOLDER" in "~"|"~/"*) FOLDER="$H${FOLDER#\~}" ;; esac
  while [[ $FOLDER == */ && ${#FOLDER} -gt 1 ]]; do FOLDER="${FOLDER%/}"; done
  SHARE="$FOLDER/self-improve-sync"; REMOTE=""; URL=""; GENV=(); GOPT=(); PROBLEM=""
  [ -d "$FOLDER" ] || { PROBLEM="The folder $FOLDER is not there."; return 1; }
  if team_dir; then                                              # the user's own notes are not for the team, and that clone is moved forward by lib/team.sh
    norm "$(cd "$TDIR" && pwd -P)"; x="$N"; norm "$(cd "$FOLDER" && pwd -P)"
    [[ $N/ != "$x"/* ]] && { [ ! -e "$FOLDER/.git" ] || [[ $x/ != "$N"/* ]]; } || { PROBLEM="$FOLDER is where your team keeps the notes it shares, and your own would go to all of them. Name another folder."; return 1; }
  fi
  [ ! -L "$SHARE" ] || { PROBLEM="$SHARE is a link to another place, so it is not used."; return 1; }
  if [ -z "${2:-}" ]; then
    read_lines "$SY/where"; where=("${L[@]}"); KNOWN="${where[2]:-}"
    [ "${where[0]:-}" = "$FOLDER" ] || { PROBLEM="$FOLDER was not set with \"sync on\". Switch it on again with that command."; return 1; }
    [ -n "${where[1]}" ] || return 0
  fi
  if ! command -v git >/dev/null 2>&1; then
    [ ! -e "$FOLDER/.git" ] || { PROBLEM="$FOLDER is a git clone, and git is not installed here."; return 1; }
    return 0
  fi
  x="$(sync_ask rev-parse --show-prefix)" || x=""
  [ -z "$x" ] || { PROBLEM="$FOLDER lies inside a git repo. Name the top folder of a clone that is meant for the notes."; return 1; }
  x="$(sync_ask remote)"
  if [ -e "$FOLDER/.git" ] && [ -n "$x" ]; then                  # without a remote: a folder like any other
    branch="$(sync_ask symbolic-ref -q --short HEAD)" || { PROBLEM="The clone in $FOLDER is not on a branch."; return 1; }
    REMOTE="$(sync_ask config "branch.$branch.remote")" || REMOTE="${x%%[$'\r\n']*}"
    x="$(sync_ask config "branch.$branch.merge")" && THERE="${x#refs/heads/}" || THERE="$branch"
    URL="$(sync_ask remote get-url --all --push "$REMOTE")" && x="$(sync_ask remote get-url --all "$REMOTE")" || { PROBLEM="The remote of the clone in $FOLDER has no address."; return 1; }
    [ ! -e "$FOLDER/.git/MERGE_HEAD" ] || { PROBLEM="A merge is unfinished in $FOLDER. Finish it there first."; return 1; }
    [[ $URL$x != *$'\n'* ]] || { PROBLEM="The remote of the clone in $FOLDER has more than one address."; return 1; }
    [[ $REMOTE != -* ]] || { PROBLEM="The remote of the clone in $FOLDER has a name that git takes for an option."; return 1; }
    sync_safe || { PROBLEM="The clone in $FOLDER has a setting of its own that is not used here${ODDKEY:+: $ODDKEY}. Such a setting can name a command for git to run. If it is yours, move it to your own git settings (git config --global) or take it out."; return 1; }
    for near in "$URL" "$x"; do ! sync_local "$near" || sync_near "$near" || { PROBLEM="The remote of the clone in $FOLDER is a folder on this computer that is not there, or has a setting that is not used here${ODDKEY:+: $ODDKEY}."; return 1; }; done
    WHERE="$(printf '%s\n' "$URL" "$x" | git hash-object --stdin 2>/dev/null)" && [ -n "$WHERE" ] || { PROBLEM="git did not answer in $FOLDER."; return 1; }      # an address can hold a password: only its fingerprint is kept
  else WHERE=""; fi
  [ -n "${2:-}" ] || [ "${where[1]}" = "$WHERE" ] || { PROBLEM="The remote of the clone in $FOLDER is not the one it was when sync was switched on. If you changed it, switch sync on again."; return 1; }
}
