# self-improve helper, one part: a new skill's steps are run once in a throwaway copy before it is kept. si.sh loads it and says for which commands.

# ---------- try-skill ----------
# The draft lies in ~/.claude/self-improve/drafts/<name>/, where nothing loads it. try-skill runs its numbered steps in order, in a copy of
# the project with a home folder of its own, and moves it to ~/.claude/skills/<name>/ when they work.
#   - A step is run only when this session has run the same command itself, as Claude Code's record of the session shows, or when it only
#     reads. So a step that stands in the draft because it stood in someone else's text is not run.
#   - What reaches out of the copy (network, deploy, push, delete, another folder) is not run, nor is a script that has such a command
#     in it. The kept skill says so. On a Mac, and on Linux with bwrap, the system also keeps the steps from the network and other folders.
#   - A step without a command is the session's: it does it in the copy and goes on with --next.
TRY_OUT='(^|[^A-Za-z0-9_.-])(curl|wget|ssh|scp|sftp|rsync|ftp|telnet|nc|gh|glab|aws|az|gcloud|gsutil|kubectl|helm|terraform|tofu|pulumi|ansible(-playbook)?|docker|podman|vercel|netlify|heroku|fly|flyctl|firebase|supabase|psql|mysql|mongo(sh)?|redis-cli|mail|sendmail|osascript|open|xdg-open|sudo|su|doas|brew|apt|apt-get|dnf|yum|choco|winget|crontab|launchctl|systemctl|kill|killall|pkill|shutdown|reboot|shred|unlink|twine|requests\.(get|post|put|delete)|urllib|urlopen|fetch\(|http\.client|socket\.)([^A-Za-z0-9_-]|$)|[a-z]+://|(^|[^A-Za-z0-9_.-])git[[:space:]]+([^;&|]*[[:space:]])?(push|fetch|pull|clone|ls-remote|submodule|send-email|clean|gc)([^A-Za-z0-9_-]|$)|(^|[^A-Za-z0-9_.-])(npm|pnpm|yarn|pip3?|uv|cargo|gem|poetry|bundle|composer|go|dotnet|mvn|gradle)[[:space:]]+([^;&|]*[[:space:]])?(install|i|ci|add|publish|login|update|upgrade|get|deploy|sync|restore)([^A-Za-z0-9_-]|$)'
TRY_WORD='(^|[^A-Za-z0-9])(deploy|publish|push|upload|delete|destroy|drop|purge|wipe|notify|send|rm|rmdir|prod|production)([^A-Za-z0-9]|$)|--hard|-delete|branch[[:space:]]+-[dD]|tag[[:space:]]+-d'      # in the step itself; in a script "delete" is often only a word
TRY_RM='(^|[^A-Za-z0-9_.-])(rm|rmdir|rmtree|mv|cp)[^;&|]*([[:space:](]["'"'"']?(/|~|\$)|\.\.)'      # in a script: only what may lie elsewhere
TRY_LOOK=' ls cat head tail wc grep egrep test [ [[ pwd date sort uniq cut tr echo printf true cd which command diff cmp basename dirname '
TRY_GIT=' status log diff show describe rev-parse ls-files blame shortlog '
TRY_SECS="${SELF_IMPROVE_TRY_SECS:-60}"

try_say() { echo "$1"; }
try_keys() {  # try_keys COMMAND -> adds to KEYS one "|program word|" for every command in it: "git tag", "make check", "python3 build.py", "release.sh"
  local c="$1" seg w a rest
  c="${c//&&/$'\n'}"; c="${c//||/$'\n'}"; c="${c//[;|&()\`]/$'\n'}"
  while IFS= read -r seg; do
    read -r w a rest <<< "$seg"
    while [[ $w =~ ^[A-Za-z_][A-Za-z0-9_]*= || $w == '!' || $w == '$' || $w == '{' || $w == if || $w == then || $w == else || $w == do || $w == while || $w == time || $w == exec ]]; do read -r w a rest <<< "$a $rest"; done
    w="${w//[\"\']/}"; a="${a//[\"\']/}"
    case "$w" in ""|fi|done|for|'}'|'#'*) continue ;; esac
    while [ "${w##*/}" = git ] && [[ $a == -* ]]; do case "$a" in -C|-c) read -r a rest <<< "$rest"; read -r a rest <<< "$rest" ;; *) read -r a rest <<< "$rest" ;; esac; done
    case "${w##*/}" in
      git|make|npm|pnpm|yarn|cargo|go|just|rake|task|uv|poetry|npx|dotnet|mvn|gradle|gradlew) KEYS+=("${w##*/} $a") ;;
      python|python3|node|ruby|perl|bash|sh|zsh|deno|bun|php) KEYS+=("${w##*/} ${a##*/}") ;;
      *) KEYS+=("${w##*/}") ;;
    esac
  done <<< "$c"
}
try_record() {  # try_record SESSION -> RAN: the keys of every shell command this session has run; fails when there is no record
  local f INPUT KEYS=() V
  RAN=()
  for f in "$D"/projects/*/"$1".jsonl; do [ -f "$f" ] && break; done
  [ -n "$1" ] && [ -f "$f" ] || return 1
  while IFS= read -r INPUT; do
    INPUT="${INPUT#*\"type\":\"tool_use\"}"; jfield command
    V="${V//\\n/$'\n'}"; V="${V//\\t/ }"; V="${V//\\\"/\"}"; V="${V//\\\\/\\}"
    [ -z "$V" ] || try_keys "$V"
  done < <(grep -h -E '"type":"tool_use".*"name":"(Bash|PowerShell)"' -- "$f" 2>/dev/null | grep -v '"isSidechain":true')
  RAN=("${KEYS[@]+"${KEYS[@]}"}")
}
try_known() {  # try_known COMMAND (inputs still as <name>): has the session run each command in it, or does it only read? Otherwise MISS names the first
  local KEYS=() k r c="$1" ok re='<[a-z][A-Za-z0-9 _-]*>'
  while [[ $c =~ $re ]]; do c="${c%%"${BASH_REMATCH[0]}"*}*${c#*"${BASH_REMATCH[0]}"}"; done
  try_keys "$c"
  for k in "${KEYS[@]+"${KEYS[@]}"}"; do
    [[ $TRY_LOOK == *" ${k%% *} "* ]] && continue
    [[ $k == "git "* && $TRY_GIT == *" ${k#git } "* ]] && continue
    ok=0
    for r in "${RAN[@]+"${RAN[@]}"}"; do [[ $r == $k ]] && { ok=1; break; }; done
    [ "$ok" = 1 ] || { MISS="$k"; return 1; }
  done
  return 0
}
try_out() {  # try_out COMMAND: does it reach out of the copy, itself or through a script it starts? WHY says how
  local c="$1" w f todo=() seen=" " text n=0
  WHY="it reaches out of the folder"
  [[ $c =~ $TRY_OUT || $c =~ $TRY_WORD ]] && return 0
  text="${c//"~/.claude/skills/$NAME/"/}"; text="${text//\/dev\/null/}"
  [[ $text =~ (^|[[:space:]=\"\'\>\<:])(/[A-Za-z]|~|\$HOME|[A-Za-z]:[\\/]) || $text =~ (^|[^.])\.\.(/|[[:space:]]|$) ]] && { WHY="it names a folder outside of the project"; return 0; }
  for w in $(set -f; printf '%s ' ${c//[;&|()<>=\"\'\`]/ }); do todo+=("$w"); done
  [[ $c =~ (^|[^A-Za-z0-9_-])make([^A-Za-z0-9_-]|$) ]] && todo+=(Makefile makefile GNUmakefile)
  [[ $c =~ (^|[^A-Za-z0-9_-])(npm|pnpm|yarn)([^A-Za-z0-9_-]|$) ]] && todo+=(package.json)
  [[ $c =~ (^|[^A-Za-z0-9_-])just([^A-Za-z0-9_-]|$) ]] && todo+=(justfile Justfile)
  while [ "${#todo[@]}" -gt 0 ] && [ "$n" -lt 40 ]; do
    w="${todo[0]}"; todo=("${todo[@]:1}"); w="${w/#\~/$TRY_DIR/home}"; w="${w#./}"
    case "$w" in /*) f="$w" ;; *) f="$TRY_CWD/$w"; [ -f "$f" ] || f="$TRY_DIR/copy/$w" ;; esac
    [ -f "$f" ] && [[ $seen != *" $f "* ]] || continue
    seen+="$f "; n=$((n + 1))
    # only what is run or read as a program: a text that is handed over may say what it likes
    case "$f" in *.sh|*.py|*.js|*.mjs|*.cjs|*.ts|*.rb|*.pl|*.ps1|*akefile|*ustfile|*/package.json) ;; *) IFS= read -r -n 2 text < "$f" 2>/dev/null; [ "$text" = '#!' ] || continue ;; esac
    text=""; IFS= read -r -d '' -n 200000 text < "$f"
    while IFS= read -r w; do
      [[ $w =~ ^[[:space:]]*(#|//) ]] && continue
      [[ $w =~ $TRY_OUT || $w =~ $TRY_RM ]] && { WHY="${f##*/} has a command in it that may reach out of the folder"; return 0; }
      [[ $w == *[/.]* ]] || continue
      for w in $(set -f; printf '%s ' ${w//[;&|()<>=,:\"\'\`\{\}\[\]]/ }); do [[ $w == *[/.]* ]] && todo+=("$w"); done
    done <<< "$text"
  done
  return 1
}
try_copy() {  # makes TRY_DIR/copy, the project as it stands, and TRY_DIR/home with the draft as the skill it will be
  local g common l t size r
  TRY_DIR="$(mktemp -d "${TMPDIR:-/tmp}/si-try.XXXXXX")" && TRY_DIR="$(cd -P "$TRY_DIR" && pwd)" || return 1
  mkdir -p "$TRY_DIR/copy" "$TRY_DIR/home/.claude/skills" "$TRY_DIR/tmp"
  size="$(du -sk "$R" 2>/dev/null)"; size="${size%%[!0-9]*}"
  [ "${size:-0}" -le 500000 ] || { WHY="the project is over 500 MB"; return 1; }
  cp -R "$R/." "$TRY_DIR/copy/" 2>/dev/null
  if [ -f "$R/.git" ]; then                               # a worktree: its .git only points at the real repository, where a tag or commit must not land
    g="$(git -C "$R" rev-parse --absolute-git-dir 2>/dev/null)"; common="$(cd "$R" && cd "$(git rev-parse --git-common-dir 2>/dev/null)" && pwd)"
    [ -n "$g" ] && [ -d "$common" ] || { WHY="its git folder was not found"; return 1; }
    rm "$TRY_DIR/copy/.git" && cp -R "$common" "$TRY_DIR/copy/.git" && cp "$g/HEAD" "$g/index" "$TRY_DIR/copy/.git/" 2>/dev/null
    [ -d "$TRY_DIR/copy/.git/worktrees" ] && rm -r "$TRY_DIR/copy/.git/worktrees" < /dev/null 2>/dev/null
  fi
  if [ -d "$TRY_DIR/copy/.git" ]; then
    git --git-dir="$TRY_DIR/copy/.git" config --unset-all core.worktree 2>/dev/null; git --git-dir="$TRY_DIR/copy/.git" config core.hooksPath /dev/null; git --git-dir="$TRY_DIR/copy/.git" config core.bare false
    [ "$(cd "$TRY_DIR/copy" && git rev-parse --absolute-git-dir 2>/dev/null)" -ef "$TRY_DIR/copy/.git" ] || { WHY="its git folder could not be copied"; return 1; }
    while IFS= read -r r; do [ -z "$r" ] || { git --git-dir="$TRY_DIR/copy/.git" config --replace-all "remote.$r.url" none:; git --git-dir="$TRY_DIR/copy/.git" config --unset-all "remote.$r.pushurl"; }; done < <(git --git-dir="$TRY_DIR/copy/.git" remote 2>/dev/null)
  fi
  TRY_GONE=""                                             # a link that leads out of the copy is taken away: writing through it would reach the real file
  while IFS= read -r l; do
    t="$(readlink "$l")"; case "$t" in /*|[A-Za-z]:*) ;; *) t="$(cd "${l%/*}" 2>/dev/null && cd "$(dirname "$t")" 2>/dev/null && pwd -P)"; [[ $t/ == "$TRY_DIR/copy/"* ]] && continue ;; esac
    rm "$l" 2>/dev/null; TRY_GONE+=" ${l##*/}"
  done < <(find "$TRY_DIR/copy" -type l 2>/dev/null)
  cp -R "$DRAFT" "$TRY_DIR/home/.claude/skills/$NAME" && TRY_CWD="$TRY_DIR/copy"
}
try_clean() { case "$1" in */si-try.??????) [ -d "$1" ] && rm -r "$1" < /dev/null 2>/dev/null ;; esac; return 0; }
try_run() {  # try_run COMMAND -> RC, OUT (the last lines): in the copy, with a clean environment, nothing on stdin and TRY_SECS to finish
  local e=() v box=() pid i=0 p="$TRY_DIR/step"
  for v in PATH LANG LC_ALL SYSTEMROOT SystemRoot WINDIR COMSPEC PATHEXT MSYSTEM PROGRAMFILES JAVA_HOME; do [ -n "${!v:-}" ] && e+=("$v=${!v}"); done
  # tools that live in the real home folder are found there
  for v in PYENV_ROOT:.pyenv NVM_DIR:.nvm CARGO_HOME:.cargo RUSTUP_HOME:.rustup GOPATH:go ASDF_DATA_DIR:.asdf VOLTA_HOME:.volta RBENV_ROOT:.rbenv; do [ -d "$H/${v#*:}" ] && e+=("${v%%:*}=$H/${v#*:}"); done
  e+=("HOME=$TRY_DIR/home" "USERPROFILE=$TRY_DIR/home" "TMPDIR=$TRY_DIR/tmp" "TEMP=$TRY_DIR/tmp" "TMP=$TRY_DIR/tmp" TERM=dumb CI=1 NO_COLOR=1 GIT_TERMINAL_PROMPT=0 GIT_ALLOW_PROTOCOL=none GIT_PAGER=cat PAGER=cat GIT_EDITOR=true EDITOR=true
      GIT_AUTHOR_NAME=try GIT_AUTHOR_EMAIL=try@example.com GIT_COMMITTER_NAME=try GIT_COMMITTER_EMAIL=try@example.com http_proxy=http://127.0.0.1:9 https_proxy=http://127.0.0.1:9 HTTP_PROXY=http://127.0.0.1:9 HTTPS_PROXY=http://127.0.0.1:9 ALL_PROXY=http://127.0.0.1:9)
  if [ -x /usr/bin/sandbox-exec ]; then box=(/usr/bin/sandbox-exec -p "(version 1)(allow default)(deny network*)(deny file-write*)(allow file-write* (subpath \"$TRY_DIR\") (subpath \"/dev\"))")
  elif command -v bwrap > /dev/null 2>&1; then box=(bwrap --ro-bind / / --dev /dev --proc /proc --bind "$TRY_DIR" "$TRY_DIR" --unshare-net --die-with-parent); fi
  [ "${#box[@]}" = 0 ] || "${box[@]}" true > /dev/null 2>&1 || box=()
  printf '%s\n' "$1" "si_rc=\$?; pwd > '$p.cwd'; exit \$si_rc" > "$p.sh"
  set -m
  ( cd "$TRY_CWD" && exec env -i "${e[@]}" "${box[@]+"${box[@]}"}" bash "$p.sh" ) > "$p.out" 2>&1 < /dev/null &
  pid=$!; set +m
  while kill -0 "$pid" 2>/dev/null && [ "$i" -lt $((TRY_SECS * 5)) ]; do sleep 0.2; i=$((i + 1)); done
  if kill -0 "$pid" 2>/dev/null; then kill -TERM -- "-$pid" 2>/dev/null; sleep 0.3; kill -KILL -- "-$pid" 2>/dev/null; wait "$pid" 2>/dev/null; RC=late
  else wait "$pid"; RC=$?; fi
  OUT="$(tail -n 4 "$p.out" 2>/dev/null | cut -c1-300)"
  if [ -f "$p.cwd" ]; then IFS= read -r v < "$p.cwd"; [[ $v/ == "$TRY_DIR/copy/"* && -d $v ]] && TRY_CWD="$v"; fi
}
try_excused() {  # after a step failed: was it only for want of what the copy does not have? WHY says what
  local v all; all="$(tail -c 20000 "$TRY_DIR/step.out" 2>/dev/null)"
  [[ $all =~ (Operation\ not\ permitted|Read-only\ file\ system|[Cc]ould\ not\ resolve|ENOTFOUND|ECONNREFUSED|Connection\ refused|127\.0\.0\.1:9|Network\ is\ unreachable|transport\ .none.\ not\ allowed) ]] && { WHY="it wanted something outside of the copy"; return 0; }
  for v in $TRY_GONE; do [[ $all == *"$v"* ]] && { WHY="it needs $v, a link to another folder"; return 0; }; done
  while IFS= read -r v; do
    case "$v" in HOME|PATH|USER|LANG|TERM|PWD|OLDPWD|SHELL|SHLVL|LOGNAME|TMPDIR|TEMP|TMP|_|?|??) continue ;; esac
    [[ $all =~ (^|[^A-Za-z0-9_])$v([^A-Za-z0-9_]|$) ]] && { WHY="it needs the variable $v, which the copy is not given"; return 0; }
  done < <(compgen -e)
  return 1
}
try_steps() {  # the draft's numbered steps -> ST (text), SC (their commands, one string each, commands apart by \x02), and INPUTS
  local line n=-1 fence="" block="" infront=0 i=0
  ST=(); SC=(); INPUTS=""; HEAD_OK=0
  local fm=0 hasname=0 hasdesc=0
  for line in "${L[@]}"; do
    i=$((i + 1))
    if [ "$i" = 1 ] && [ "$line" = --- ]; then fm=1; continue; fi
    if [ "$fm" = 1 ]; then case "$line" in ---) fm=0 ;; "name: $NAME") hasname=1 ;; "description: "?*) hasdesc=1 ;; esac; continue; fi
    if [ -n "$fence" ]; then
      if [[ $line =~ ^[[:space:]]*\`\`\` ]]; then [ "$n" -ge 0 ] && [ "$fence" = sh ] && SC[$n]+="${SC[$n]:+$'\x02'}$block"; fence=""; else block+="${block:+$'\n'}${line#"${line%%[![:space:]]*}"}"; fi
      continue
    fi
    if [[ $line =~ ^[[:space:]]*\`\`\`[[:space:]]*([a-z]*) ]]; then case "${BASH_REMATCH[1]}" in ""|bash|sh|shell|zsh|console) fence=sh ;; *) fence=no ;; esac; block=""; continue; fi
    if [[ $line =~ ^Inputs?:(.*) ]]; then INPUTS="${BASH_REMATCH[1]}"; infront=1; continue; fi
    if [[ $line =~ ^[0-9]+[.\)][[:space:]]+(.*) ]]; then n=$((n + 1)); ST[$n]="${BASH_REMATCH[1]}"; SC[$n]=""; infront=0; try_spans "$n" "${BASH_REMATCH[1]}"; continue; fi
    case "$line" in "") infront=0 ;; "Not settled:"*|"#"*) n=$((n < 0 ? -1 : n)); infront=2 ;; esac
    [ "$infront" = 1 ] && INPUTS+=" $line"
    [ "$infront" = 0 ] && [ "$n" -ge 0 ] && [ -n "$line" ] && { ST[$n]+=" $line"; try_spans "$n" "$line"; }
  done
  [ "$hasname$hasdesc" = 11 ] && HEAD_OK=1
}
try_spans() {  # try_spans N TEXT: the `code` in a step's text that is a command goes into SC[N]
  local rest="$2" span before w run re='(^|[[:space:](])([Rr]un|[Ee]xecute|[Ss]tart|[Cc]all|[Uu]se|[Ww]ith|[Tt]hen|[Vv]ia|[Bb]y|and|or)[[:space:]]*$'
  before=""
  while [[ $rest == *\`*\`* ]]; do
    before+="${rest%%\`*}"; rest="${rest#*\`}"; span="${rest%%\`*}"; rest="${rest#*\`}"
    run=0; [[ $before =~ $re || $before =~ :[[:space:]]*$ || $before =~ ^[[:space:]]*$ ]] && run=1
    before=" x"
    w="${span%%[[:space:]]*}"
    [[ $w =~ ^[A-Za-z_][A-Za-z0-9_]*= && $span == *" "* ]] && { w="${span#* }"; w="${w%%[[:space:]]*}"; }
    [[ $w =~ ^(\./|~/|[a-z])[A-Za-z0-9_./~-]*$ ]] || continue
    if [ "$span" = "$w" ]; then [ "$run" = 1 ] && { [[ $w == */* && $w != */ ]] || type -P "$w" > /dev/null; } || continue      # one word: a command only where the text says to run it
    else type -P "$w" > /dev/null || [ "$run" = 1 ] || continue; fi
    SC[$1]+="${SC[$1]:+$'\x02'}$span"
  done
}
mode_try_skill() {  # try-skill NAME [--with input=value]... [--next] [--ok] [--session ID]
  local NAME="${1:-}" sid="" next=0 okd=0 given=() a V N R DRAFT L=() ST=() SC=() RAN=() INPUTS="" HEAD_OK n c k v bad="" MISS WHY OUT RC state notes=() todo=() at=0 hand=-1 TRY_DIR="" TRY_CWD="" TRY_GONE="" mode ran=0 sum rec=1
  shift
  while [ $# -gt 0 ]; do case "$1" in --with) given+=("${2:-}"); shift ;; --next) next=1 ;; --ok) okd=1 ;; --session) clean_id "${2:-}"; sid="$ID"; shift ;; *) echo "Use: si.sh try-skill <name> [--with <input>=<value>]... [--next] [--ok] [--session ID]"; return 2 ;; esac; shift; done
  [ -z "${CLAUDE_CODE_SESSION_ID:-}" ] || { clean_id "$CLAUDE_CODE_SESSION_ID"; sid="$ID"; }
  [[ $NAME =~ ^[a-z0-9][a-z0-9-]*$ ]] || { echo "Not tried: a skill's name has small letters, digits and hyphens only."; return 2; }
  DRAFT="$SI/drafts/$NAME"; state="$SI/drafts/.$NAME.try"
  [ -f "$DRAFT/SKILL.md" ] || { echo "Not tried: write the draft to ~/.claude/self-improve/drafts/$NAME/SKILL.md first."; return 1; }
  [ ! -e "$D/skills/$NAME" ] || { echo "Not tried: there is a skill $NAME already. Fix that one, or choose another name."; return 1; }
  note_off "$sid" "$HERE" 1 || return 0
  load_settings; setting mode auto; mode="$V"
  sum="$(cat "$DRAFT"/* 2>/dev/null | cksum)"
  read_lines "$DRAFT/SKILL.md"; try_steps
  if [ "$okd" = 1 ] && [ -f "$state" ]; then              # tried before, shown, and agreed to
    read_state; [ "$at" = done ] && [ "$v" = "$sum" ] && { try_keep; return; }
    at=0; notes=()
  fi
  if [ "$next" = 1 ]; then
    [ -f "$state" ] && read_state && [ -d "$TRY_DIR/copy" ] && [ "$v" = "$sum" ] || { echo "Not tried: there is no try of this draft to go on with, or the draft was changed since. Start again without --next."; return 1; }
    hand="$at"
  else
    if [ -f "$state" ]; then read_state; try_clean "$TRY_DIR"; rm "$state"; at=0; notes=(); given=("${given[@]+"${given[@]}"}"); fi
  fi
  # what can be seen without running anything
  [ "$HEAD_OK" = 1 ] || bad="its head needs \"name: $NAME\" and a description"
  [ -n "$bad" ] || [ "${#ST[@]}" -gt 0 ] || bad="it has no numbered steps"
  repo_root "$HERE"
  for c in "$R" "$(cd "$R" 2>/dev/null && pwd -P)" "$H"; do
    [ -n "$c" ] && [ "$c" != / ] || continue
    for a in "${L[@]}"; do [ -n "$bad" ] || [[ $a != *"$c"* ]] || bad="it names a folder of today, $c; make it an input, or a path inside the project"; done
  done
  for (( n = 0; n < ${#ST[@]}; n++ )); do
    [ -n "$bad" ] && break
    c="${SC[$n]}"
    while [[ $c =~ \<([a-z][A-Za-z0-9\ _-]*)\> ]]; do      # an input nobody is told about
      k="${BASH_REMATCH[1]}"; c="${c#*"<$k>"}"
      a="${INPUTS//[-_]/ }"; [[ " $a " == *"${k//[-_]/ }"* ]] || { bad="step $((n + 1)) needs <$k>, which the line \"Inputs:\" does not name"; break; }
      v=""; for a in "${given[@]+"${given[@]}"}"; do [ "${a%%=*}" = "$k" ] && v=1; done
      [ -n "$v" ] || [[ " ${todo[*]:-} " == *" --with \"$k=...\" "* ]] || todo+=("--with \"$k=...\"")
    done
    a="${SC[$n]} ${ST[$n]}"
    while [[ $a == *"~/.claude/skills/$NAME/"* ]]; do a="${a#*"~/.claude/skills/$NAME/"}"; k="${a%%[^A-Za-z0-9_./-]*}"; k="${k%.}"; [ -e "$DRAFT/$k" ] || { bad="step $((n + 1)) needs its own file $k, which is not in the draft"; break; }; done
  done
  [ -z "$bad" ] || { echo "Broken: $bad. Correct the draft and try again."; return 1; }
  [ "${#todo[@]}" = 0 ] || { echo "Give a value for each input, one the next run could have, not today's: ${todo[*]}"; return 1; }
  for a in "${given[@]+"${given[@]}"}"; do [[ ${a#*=} =~ ^[A-Za-z0-9][A-Za-z0-9._/@:+\ -]*$ && ${a#*=} != *..* ]] || { echo "Not tried: the value of ${a%%=*} may have letters, digits, spaces and . _ / @ : + - only."; return 1; }; done
  try_record "$sid" || rec=0
  if [ "$next" = 0 ]; then
    [ "$R" != "$H" ] && [ "$R" != / ] && [ -n "$R" ] || { echo "Not tried: run this in the folder of the project."; return 1; }
    WHY="the copy could not be made"; try_copy || { try_clean "$TRY_DIR"; echo "Not tried: $WHY. Nothing was run. Say so to the user in one line; the draft stays where it is."; return 1; }
  fi
  for (( n = at; n < ${#ST[@]}; n++ )); do
    k="${ST[$n]%%\`*}"
    if [ "$hand" != "$n" ] && { [ -z "${SC[$n]}" ] || [[ $k =~ (^|[^A-Za-z])([Ss]et|[Ee]dit|[Cc]hange|[Ww]rite|[Aa]dd|[Uu]pdate|[Mm]ove|[Bb]ump|[Pp]ut|[Rr]eplace|[Cc]reate|[Ff]ill|[Ii]nsert|[Rr]aise)([^A-Za-z]|$) ]]; }; then
      write_state "$n"
      echo "Step $((n + 1)) is yours: \"${ST[$n]:0:300}\""
      echo "Do what it changes in files, in this copy only: $TRY_DIR/copy   (nothing, if it changes no file). Then run the same command again with --next."
      return 0
    fi
    c="${SC[$n]}"
    while [ -n "$c" ]; do
      a="${c%%$'\x02'*}"; if [[ $c == *$'\x02'* ]]; then c="${c#*$'\x02'}"; else c=""; fi
      k="$a"; for v in "${given[@]+"${given[@]}"}"; do while [[ $a == *"<${v%%=*}>"* ]]; do a="${a%%"<${v%%=*}>"*}${v#*=}${a#*"<${v%%=*}>"}"; done; done
      if try_out "$a"; then notes+=("step $((n + 1)), \`${k%%$'\n'*}\`: $WHY"); continue; fi
      if ! try_known "$k"; then
        [ "$rec" = 1 ] || { notes+=("step $((n + 1)), \`${k%%$'\n'*}\`: there is no record of what this session ran"); continue; }
        bad="step $((n + 1)) is not what was run: this session never ran \"$MISS\". It was not tried. Write the command as it worked"; break 2
      fi
      if [[ $a =~ \$\{?([A-Z][A-Z0-9_]{2,}) ]] && [[ $a != *"${BASH_REMATCH[1]}="* && ${BASH_REMATCH[1]} != HOME && ${BASH_REMATCH[1]} != PWD ]]; then notes+=("step $((n + 1)), \`${k%%$'\n'*}\`: it needs the variable ${BASH_REMATCH[1]}"); continue; fi
      try_run "$a"
      case "$RC" in
        0) ran=$((ran + 1)) ;;
        late) notes+=("step $((n + 1)), \`${k%%$'\n'*}\`: it was stopped after $TRY_SECS seconds") ;;
        *) if [ "$RC" = 1 ] && [ -z "$OUT" ] && [[ $a =~ ^[[:space:]]*(grep|egrep|test|\[|diff|cmp|git[[:space:]]+(grep|diff)) ]]; then ran=$((ran + 1))      # a look that found nothing
           elif try_excused; then notes+=("step $((n + 1)), \`${k%%$'\n'*}\`: $WHY")
           else note_secret "$OUT" && OUT="(its output looked like it held a secret and is left out)"; bad="step $((n + 1)), \`$a\`, ended with $RC in a fresh copy: ${OUT//$'\n'/ / }"; break 2; fi ;;
      esac
    done
  done
  try_clean "$TRY_DIR"; TRY_DIR=""
  if [ -n "$bad" ]; then [ -f "$state" ] && rm "$state"; echo "Broken: ${bad//"${TMPDIR:-/tmp}"/}. Correct the draft and try again. If it cannot be put right, do not keep it, and tell the user in one line."; return 1; fi
  write_state done
  if [ "$mode" = ask ] && [ "$okd" = 0 ]; then
    echo "Tried: every step that could be tried works. Proposed: new skill $NAME. Show its text and wait; after the user agrees run this again with --ok."
    for a in "${notes[@]+"${notes[@]}"}"; do echo "Not tried: $a"; done; return 0
  fi
  try_keep
}
write_state() { { printf '%s\n' "$1" "$sum" "$TRY_DIR" "$TRY_CWD" "$TRY_GONE"; for a in "${given[@]+"${given[@]}"}"; do printf 'with %s\n' "$a"; done; for a in "${notes[@]+"${notes[@]}"}"; do printf 'note %s\n' "$a"; done; } > "$state"; }
read_state() {  # sets at, v (the draft's sum then), the copy, given and notes
  local L=() l; read_lines "$state"; at="${L[0]:-0}"; v="${L[1]:-}"; TRY_DIR="${L[2]:-}"; TRY_CWD="${L[3]:-}"; TRY_GONE="${L[4]:-}"; notes=(); given=()
  for l in "${L[@]:5}"; do case "$l" in "with "*) given+=("${l#with }") ;; "note "*) notes+=("${l#note }") ;; esac; done
  [[ $at =~ ^[0-9]+$ || $at = done ]]
}
try_keep() {  # the draft becomes the skill, with a line for each step that was not tried
  local W=() a joined
  read_lines "$DRAFT/SKILL.md"; W=("${L[@]}")
  if [ "${#notes[@]}" -gt 0 ]; then W+=("" "Not tried when this skill was made:"); for a in "${notes[@]}"; do W+=("- $a"); done; fi
  printf -v joined '%s\n' "${W[@]}"
  if note_secret "$joined"; then echo "Not saved: the skill looks like it contains $KIND. Name where the value lives instead."; return 1; fi
  mkdir -p "$D/skills" && write_file "$DRAFT/SKILL.md" && mv "$DRAFT" "$D/skills/$NAME" || { echo "Not saved: ~/.claude/skills/$NAME could not be written."; return 1; }
  rm "$state" 2>/dev/null; today; add_line "$LOG" "- $T new skill $NAME: tried in a copy, ${#notes[@]} commands not tried"
  echo "Saved: new skill $NAME -> ~/.claude/skills/$NAME/SKILL.md"
  for a in "${notes[@]+"${notes[@]}"}"; do echo "Not tried: $a"; done
  [ "${#notes[@]}" = 0 ] || echo "Tell the user in one line which steps were not tried."
}
