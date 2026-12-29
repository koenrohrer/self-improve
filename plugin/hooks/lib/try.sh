# self-improve helper, one part: a new skill's steps are run once in a throwaway copy before it is kept. si.sh loads it and says for which commands.

# ---------- try-skill ----------
# The draft lies in ~/.claude/self-improve/drafts/<name>/, where nothing loads it. try-skill runs its numbered steps in order, in a copy of
# the project with a home folder of its own, and moves it to ~/.claude/skills/<name>/ when they work.
#   - A step is run only when this session has run the same command itself, as Claude Code's record of the session shows, or when it only
#     reads. So a step that stands in the draft because it stood in someone else's text is not run.
#   - What reaches out of the copy (network, deploy, push, delete, another folder) is not run, nor is a script that has such a command
#     in it. The kept skill says so. On a Mac, and on Linux with bwrap, the system also keeps the steps from the network and other folders.
#   - A step without a command is the session's: it does it in the copy and goes on with --next.
SP=$' \t\n\r\v\f'      # the blanks in a pattern that reads a word up to its end. Not [:space:]: with no language set, =~ in Git Bash takes the byte A0 for one, and many letters end in it
TRY_OUT='(^|[^A-Za-z0-9_.-])(curl|wget|ssh|scp|sftp|rsync|ftp|telnet|nc|gh|glab|aws|az|gcloud|gsutil|kubectl|helm|terraform|tofu|pulumi|ansible(-playbook)?|docker|podman|vercel|netlify|heroku|fly|flyctl|firebase|supabase|psql|mysql|mongo(sh)?|redis-cli|mail|sendmail|osascript|open|xdg-open|sudo|su|doas|brew|apt|apt-get|dnf|yum|choco|winget|crontab|launchctl|systemctl|kill|killall|pkill|shutdown|reboot|shred|unlink|twine|pbcopy|pbpaste|mdls|mdfind|simctl|networksetup|systemsetup|scutil|tmutil|pmset|diskutil|hdiutil|dscl|gsettings|dconf|notify-send|busctl|dbus-send|gdbus|secret-tool|xclip|xsel|wl-copy|wl-paste|tmux)([[:space:]]|$)|(^|[^A-Za-z0-9_.-])(defaults[[:space:]]+(-[a-zA-Z]+[[:space:]]+)*(read|read-type|write|rename|delete|import|export|domains|find)|security[[:space:]]+[a-z]+-[a-z-]+|shortcuts[[:space:]]+(run|list|view|sign))([[:space:]]|$)|(requests\.(get|post|put|delete)|urllib|urlopen|fetch\(|http\.client|socket\.|Invoke-(WebRequest|RestMethod))|[a-z]+://|(^|[^A-Za-z0-9_.-])git[[:space:]]+([^;&|]*[[:space:]])?(push|fetch|pull|clone|ls-remote|submodule|send-email|clean|gc)([^A-Za-z0-9_-]|$)|(^|[^A-Za-z0-9_.-])(npm|pnpm|yarn|pip3?|uv|cargo|gem|poetry|bundle|composer|go|dotnet|mvn|gradle)[[:space:]]+([^;&|]*[[:space:]])?(install|i|ci|add|publish|login|update|upgrade|get|deploy|sync|restore)([^A-Za-z0-9_-]|$)'
TRY_WORD='(^|[^A-Za-z0-9])(deploy|publish|push|upload|delete|destroy|drop|purge|wipe|notify|send|rm|rmdir|prod|production)([^A-Za-z0-9]|$)|--hard|-delete|branch[[:space:]]+-[dD]|tag[[:space:]]+-d'      # in the step itself; in a script "delete" is often only a word
TRY_RM='(^|[^A-Za-z0-9_.-])(rm|rmdir|rmtree|mv|cp)[^;&|]*(['"$SP"'(]["'"'"']?(/|~|\$)|\.\.)'      # in a script: only what may lie elsewhere
TRY_LOOK='^(git (status|log|diff|show|describe|rev-parse|ls-files)|ls|cat|head|tail|wc|grep|test|pwd)( +([A-Za-z0-9_./:@^~=%#*{},+-]+|"[^"$`\\]*"|'"'[^']*'"'))*$'      # commands that only read, in plain words
TRY_LONG='^--((oneline|short|branch|stat|shortstat|numstat|name-only|name-status|cached|staged|porcelain|tags|all|graph|decorate|abbrev|abbrev-ref|abbrev-commit|format|pretty|date|max-count|since|until|after|before|author|grep|reverse|first-parent|no-merges|merges|exit-code|quiet|show-toplevel|verify|is-inside-work-tree|always|dirty|long|match|others|exclude-standard|modified|follow|patch|no-patch|no-color|word-diff|unified|ignored)(=.*)?)?$'      # git's switches that only choose what is shown; it takes shortened ones too
TRY_RUNS='(^|[[:space:];&|(])([^'"$SP"';&|(]*/)?(bash|sh|zsh|dash|source|\.|python[0-9.]*|node|ruby|perl|php|deno|bun|make|just|npm|pnpm|yarn|npx|env|exec|xargs|eval|command|nohup|time)(['"$SP"']+(run|exec|-[^'"$SP"']+))*['"$SP"']+'      # what stands behind these is the program
TRY_AWAY='(^|[]["=>< :(,'"'"'])(/[A-Za-z]|~|\$HOME|\$\{HOME|[A-Za-z]:[\\/])|(^|[^.])\.\.(/|[[:space:]]|$)'
TRY_EXE='(^|[^A-Za-z0-9_.+-])([A-Za-z0-9_.+-]*[A-Za-z0-9_+-])\.([eE][xX][eE]|[cC][mM][dD]|[bB][aA][tT])(["'"'"']?)([^]A-Za-z0-9_."'"'"'-]|$)'      # a program as Windows names it
TRY_SECS="${SELF_IMPROVE_TRY_SECS:-60}"
TRY_KB="${SELF_IMPROVE_TRY_KB:-500000}"      # what a copy may take; 60 seconds and 200,000 files for a project over that

try_parts() {  # try_parts COMMAND -> PART: its commands one by one, cut at && || ; and line ends outside of quotes; whole when it is more than a plain row of them
  local c="$1" cur="" k
  PART=()
  if [ "${#c}" -gt 4000 ] || [[ $c == *'<<'* || $c =~ (^|[\;\&\|[:space:]])(for|while|until|if|case|function|\{|\()([[:space:]]|$) ]]; then PART=("$c"); return; fi
  while [ -n "$c" ]; do
    case "$c" in
      '&&'*|'||'*) PART+=("$cur"); cur=""; c="${c:2}" ;;
      ';'*|$'\n'*) PART+=("$cur"); cur=""; c="${c:1}" ;;
      [\"\'\\]*) if [[ $c =~ ^(\\.|\"([^\"\\]|\\.)*\"|\'[^\']*\') ]]; then cur+="${BASH_REMATCH[0]}"; c="${c:${#BASH_REMATCH[0]}}"; else cur+="${c:0:1}"; c="${c:1}"; fi ;;
      *) k="${c%%[\"\'\\;&|$'\n']*}"; [ -n "$k" ] || k="${c:0:1}"; cur+="$k"; c="${c:${#k}}" ;;
    esac
  done
  PART+=("$cur")
}
try_bare() {  # try_bare TEXT -> BARE: curl.exe, "C:/x y/CURL.EXE" and npm.cmd by the names the lists have, curl and npm. To be compared only, never to be run
  local m n q
  BARE="$1"; [[ $1 == *.[eE][xX][eE]* || $1 == *.[cC][mM][dD]* || $1 == *.[bB][aA][tT]* ]] || return 0
  while [[ $BARE =~ $TRY_EXE ]]; do
    m="${BASH_REMATCH[0]}"; n="${BASH_REMATCH[2]}"; q="${BASH_REMATCH[4]:+ }${BASH_REMATCH[5]}"; set -- "${BASH_REMATCH[1]}"
    if (( BASH_VERSINFO[0] >= 4 )); then n="${n,,}"; else n="$(printf '%s' "$n" | tr '[:upper:]' '[:lower:]')"; fi
    BARE="${BARE%%"$m"*}$1$n$q${BARE#*"$m"}"
  done
}
try_plain() {  # try_plain COMMAND -> N: one space between words, and without what only shortens its output
  local re='^(.*'"$INK"')[[:space:]]*(2>&1|\|[[:space:]]*(tail|head)([[:space:]]+-n?[[:space:]]*[0-9]+)?)$'
  N="${1//$'\t'/ }"; while [[ $N == *"  "* ]]; do N="${N//  / }"; done; N="${N# }"; N="${N% }"
  while [[ $N =~ $re ]]; do N="${BASH_REMATCH[1]}"; done
}
try_record() {  # try_record SESSION -> RAN: every shell command that this session has run and that worked, and FORMS, the git ones by their form; fails when there is no record
  local f line INPUT V N good=" " PART k id TEXTS FORM
  RAN=(); FORMS=()
  for f in "$D"/projects/*/"$1".jsonl; do [ -f "$f" ] && break; done
  [ -n "$1" ] && [ -f "$f" ] || return 1
  # api-request-blob: newer records keep a copy of some results, without the word that it failed
  while IFS= read -r id; do good+="$id "; done < <(grep -h '"type":"tool_result"' -- "$f" 2>/dev/null | grep -v -e '"is_error":true' -e '"isSidechain":true' -e '"type":"api-request-blob"' | grep -o '"tool_use_id":"[A-Za-z0-9_-]*"' | cut -d'"' -f4)
  while IFS= read -r line; do
    while [[ $line == *'"type":"tool_use"'* ]]; do
      line="${line#*\"type\":\"tool_use\"}"; INPUT="$line"
      jfield name; [ "$V" = Bash ] || continue
      jfield id; [ -n "$V" ] && [[ $good == *" $V "* ]] || continue
      jfield command; [ -n "$V" ] || continue
      V="${V//\\\\/$'\x03'}"; V="${V//\\n/$'\n'}"; V="${V//\\t/ }"; V="${V//\\\"/\"}"; V="${V//$'\x03'/\\}"
      try_plain "$V"; RAN+=("$N"); try_parts "$V"
      for k in "${PART[@]}"; do try_plain "$k"; [ -z "$N" ] || RAN+=("$N"); done
      if [[ $V == *'<<'* ]]; then      # what stood beside a text in the same call was run too
        try_texts "$V" ran; [[ $TEXTS != *'<<'* ]] || continue
        try_parts "$TEXTS"; for k in "${PART[@]}"; do try_plain "$k"; [[ -z $N || $N == *$'\x04'* ]] || RAN+=("$N"); done
      fi
    done
  done < <(grep -h '"type":"tool_use"' -- "$f" 2>/dev/null | grep -v '"isSidechain":true' | tail -n 400 | LC_ALL=C cut -c1-12000)
  for k in "${RAN[@]+"${RAN[@]}"}"; do [[ $k == 'git '* ]] || continue; try_form "$k"; [ -z "$FORM" ] || FORMS+=("$FORM"); done
  return 0
}
try_arg() {  # try_arg TEXT: is what stands next, behind TEXT, surely an argument of a program, and not the program, a script it runs or a setting? In doubt it is not
  local c="$1" z="" k s w BARE dup='[0-9]*>&([0-9]+|-)([[:space:];&|]|$)' nl=$'\n' on=$'\\\n' runs='^(bash|sh|zsh|dash|ksh|fish|python[0-9.]*|node|tsx|ts-node|ruby|perl|php|lua|Rscript|java|deno|bun|just|npm|pnpm|yarn|npx|make)$'
  local wraps='^(env|exec|command|builtin|nohup|time|nice|ionice|xargs|eval|timeout|setsid|stdbuf|chroot|find|parallel|watch|flock|script|strace|arch|caffeinate|unshare|busybox|trap|source|\.|for|case|select|function|coproc|if|while|until)$'
  while [[ $c == *"$on"* ]]; do c="${c%%"$on"*}${c#*"$on"}"; done      # a line that goes on
  [[ $c != *\`* && $c != *'$('* && $c != *'<('* && $c != *'>('* ]] || return 1
  while [ -n "$c" ]; do                                    # z = the text with Q for what is quoted, up to a quote that is still open
    case "$c" in
      \\*) return 1 ;;
      [\"\']*) [[ $c =~ ^(\"([^\"\\]|\\.)*\"|\'[^\']*\') ]] || break; k="${BASH_REMATCH[0]}"; c="${c:${#k}}"; try_bare "$k"; if [ "$BARE" = "$k" ]; then z+=Q; else BARE="${BARE% }"; z+="${BARE##*[!A-Za-z0-9_.+-]}"; fi ;;      # a quoted program that is named with its .exe is that program
      *) k="${c%%[\"\'\\]*}"; z+="$k"; c="${c:${#k}}" ;;
    esac
  done
  while [[ $z =~ $dup ]]; do k="${BASH_REMATCH[0]}"; z="${z%%"$k"*} ${BASH_REMATCH[2]}${z#*"$k"}"; done
  [[ ! $z =~ (^|[][[:space:]\;\&\|\(\)])# && ! $z =~ \>\||\&\>|[\<\>]\&|\<\< ]] || return 1
  while [[ $z == *"$nl"* ]]; do z="${z%%"$nl"*};${z#*"$nl"}"; done; s="${z##*[;&|(]}"; [[ $s != *[\<\>]* ]] || return 1
  while [[ $s =~ ^[[:space:]]*(do|then|else|!|[A-Za-z_][A-Za-z0-9_]*=[^$SP]*)[$SP]+ ]]; do s="${s#"${BASH_REMATCH[0]}"}"; done
  [[ $s =~ ^[[:space:]]*(\[|[A-Za-z0-9_./-]+)[[:space:]]+(.*)$ ]] || return 1
  w="${BASH_REMATCH[1]##*/}"; s="${BASH_REMATCH[2]}"; try_bare "$w"; w="$BARE"
  [[ ! $w =~ $wraps && ! $w =~ ^[0-9]+$ && ! "$w $s" =~ ^git\ +-c && ! $s =~ (^|[$SP])(run|run-script|exec|x|dlx)([$SP]+-[^$SP]+)*[$SP]+[^$SP]*$ ]] || return 1
  [[ $w =~ $runs ]] || return 0
  [ "$w" = make ] && [[ $s =~ (^|[[:space:]])[A-Z_]*(VERSION|TAG|NAME|TARGET|ENV)=$ ]] && return 0
  [[ $w != make && $s != -* && ${s#run } =~ ^[^$SP]+[$SP] ]]      # the script is there already, and no switch in front of it
}
try_same() {  # try_same STEP COMMAND: is STEP that very command, but for the values of its inputs? An input never stands for the program
  local s="$1" c="$2" pre="" lit re='<[a-z][A-Za-z0-9 _-]*>' val='^[A-Za-z0-9][A-Za-z0-9._/@:+-]*' name
  while [[ $s =~ $re ]]; do
    name="${BASH_REMATCH[0]}"; lit="${s%%"$name"*}"; s="${s#*"$name"}"
    pre+="$lit"; try_arg "$pre" || return 1; pre+=x
    [[ $c == "$lit"* ]] || return 1
    c="${c#"$lit"}"; [[ $c =~ $val ]] || return 1
    # the value goes on to where the next fixed text begins
    lit="${BASH_REMATCH[0]}"; name="${s%%<*}"
    if [ -n "$name" ] && [[ $lit == *"$name"* ]]; then lit="${lit%%"$name"*}"; fi
    while [ -n "$lit" ] && [ -n "${name:0:1}" ] && [[ ${c#"$lit"} != "${name:0:1}"* ]]; do lit="${lit%?}"; done
    [ -n "$lit" ] || return 1
    c="${c#"$lit"}"
  done
  [ "$c" = "$s" ]
}
try_looks() {  # does COMMAND only read? Each part of it, and each command of a pipe
  local PART p q k N ws BARE c="$1" re='<[a-z][A-Za-z0-9 _-]*>'
  [[ $c != *'$('* && $c != *\`* ]] || return 1
  while [[ $c =~ $re ]]; do c="${c%%"${BASH_REMATCH[0]}"*}x${c#*"${BASH_REMATCH[0]}"}"; done
  try_parts "$c"
  for p in "${PART[@]}"; do
    try_plain "$p"; q="$N"; [ -n "$q" ] || continue
    while :; do
      N="${q%%|*}"; N="${N% }"; N="${N# }"; k="${N%% *}"; try_bare "$k"; N="$BARE${N#"$k"}"
      [[ $N =~ $TRY_LOOK && ! $N =~ (^|\ )(-o|-O|-c|--output|--ext-diff|--textconv|--open|--compress|--files0|-C) ]] || return 1
      N="${N//[\"\']/}"; [[ $N =~ (^|[^@])\{ ]] && return 1
      if [[ $N == git\ * ]]; then IFS=' ' read -r -a ws <<< "$N"; for k in "${ws[@]}"; do [[ $k == --* && ! $k =~ $TRY_LONG ]] && return 1; done; fi
      [[ $q == *'|'* ]] || break; q="${q#*|}"
    done
  done
}
try_known() {  # try_known COMMAND (inputs still as <name>): has the session run each part of it, and did it work, or does it only read? Otherwise MISS says which not
  local PART p k r N TEXTS ok own="~/.claude/skills/$NAME/" RAN=("${RAN[@]+"${RAN[@]}"}") i c="$1" re
  # a script of the skill's own was run from another folder in the session: only its name counts
  while [[ $c == *"$own"* ]]; do
    k="${c#*"$own"}"; k="${k%%[^A-Za-z0-9_./-]*}"; c="${c%%"$own"*}${c#*"$own"}"; re="[^$SP\"']*/${k//./\\.}"
    for (( i = 0; i < ${#RAN[@]}; i++ )); do r="${RAN[$i]}"; [[ -n $k && $r =~ $re ]] && RAN[$i]="${r%%"${BASH_REMATCH[0]}"*}$k${r#*"${BASH_REMATCH[0]}"}"; done
  done
  set -- "$c"
  try_plain "$1"; for r in "${RAN[@]+"${RAN[@]}"}"; do try_same "$N" "$r" && return 0; done
  try_texts "$1"; try_parts "$TEXTS"
  for p in "${PART[@]}"; do
    try_plain "$p"; [ -n "$N" ] || continue
    try_looks "$N" && continue
    ok=0; for r in "${RAN[@]+"${RAN[@]}"}"; do try_same "$N" "$r" && { ok=1; break; }; done
    [ "$ok" = 1 ] || try_alike "$N" && continue
    MISS="$N"; WAS=""; p="${N%% *}"; k="${N#"$p" }"; k="${k%% *}"      # what the session ran instead, to put it right
    for r in "${RAN[@]+"${RAN[@]}"}"; do [[ $r != *$'\n'* && ${#r} -lt 200 ]] && { [[ $r == "$p $k"* ]] || { [ -z "$WAS" ] && [[ $r == "$p"* ]]; }; } && WAS="$r"; done
    return 1
  done
  return 0
}
try_words() { local x; for x in $(set -f; printf '%s ' ${1//[;&|()<>=,:@+\"\'\`\{\}\[\]]/ }); do printf '%s\n' "$x"; done; }
try_tools() {  # try_tools LINE: it calls make, just or npm: their files are looked at too, and CALLED holds the names that may be started there
  local w d BARE words=()
  try_bare "$1"; [[ $BARE =~ (^|[^A-Za-z0-9_-])(make|just|npm|pnpm|yarn|MAKE)([^A-Za-z0-9_-]|$) ]] || return 0
  while IFS= read -r w; do words+=("$w"); [[ $CALLED == *" $w "* ]] || CALLED+="$w "; done < <(try_words "$1")
  for d in . "${words[@]}"; do [ -d "$TRY_CWD/$d" ] && todo+=("$d/Makefile" "$d/makefile" "$d/GNUmakefile" "$d/justfile" "$d/package.json"); done
}
try_rules() {  # try_rules FILE -> text: only what the names in CALLED start there, with what those start in turn
  local line on name w was="" first="" L=() re='^([^:=#[:space:]][^:=#]*):([^=]|$)' js='^[[:space:]]*"([^"]+)":[[:space:]]*"(.*)"'
  read_lines "$1"
  if [[ $1 == */package.json ]]; then [ "${#L[@]}" -gt 3 ] || { text="${L[*]}"; return; }
  else for line in "${L[@]}"; do if [[ $line =~ $re && $line != .* ]]; then name="${BASH_REMATCH[1]}"; [ -n "$first" ] || first="${name%% *}"; for w in $name; do [[ $CALLED == *" $w "* ]] && first=-; done; fi; done; [ "$first" = - ] || CALLED+="$first "; fi
  while [ "$was" != "$CALLED" ]; do
    was="$CALLED"; text=""; on=0
    for line in "${L[@]}"; do
      if [[ $1 == */package.json ]]; then
        [[ $line =~ $js ]] || continue
        name="${BASH_REMATCH[1]}"; w="${name#pre}"; [[ $CALLED == *" $name "* || $CALLED == *" $w "* || $CALLED == *" ${name#post} "* ]] || continue
        line="${BASH_REMATCH[2]}"
      elif [[ $line == [[:space:]]* ]]; then [ "$on" = 1 ] || continue
      elif [[ $line =~ $re ]]; then
        on=0; name="${BASH_REMATCH[1]}"; for w in $(set -f; printf '%s ' $name); do [[ $w == *%* || $w == .* || $CALLED == *" $w "* ]] && on=1; done
        [ "$on" = 1 ] || continue
        while IFS= read -r w; do [[ $CALLED == *" $w "* ]] || CALLED+="$w "; done < <(try_words "$line")
      else on=0; fi
      text+="$line"$'\n'; try_tools "$line"
    done
  done
}
try_code() {  # try_code LINE: the files that are run in it, for CODE
  local c w PART BARE
  try_bare "$1"
  for c in "$1" "$BARE"; do while [[ $c =~ $TRY_RUNS[\"\']?([^$SP\;\&\|\"\']+) ]]; do w="${BASH_REMATCH[6]}"; c="${c#*"${BASH_REMATCH[0]}"}"; CODE+="${w#./} "; done; done
  try_parts "$1"; for c in "${PART[@]}"; do try_plain "$c"; w="${N%% *}"; [[ $w == */* ]] && CODE+="${w#./} "; done
}
try_out() {  # try_out COMMAND: does it reach out of the copy, itself or through a script it starts? WHY says how
  local c="$1" w f x todo=() seen=$'\n' text="$1" n=0 own="~/.claude/skills/$NAME/" CALLED=" " CODE=" " N cut BARE
  WHY="it reaches out of the folder"
  try_bare "$c"; [[ $c =~ $TRY_OUT || $c =~ $TRY_WORD || $BARE =~ $TRY_OUT || $BARE =~ $TRY_WORD ]] && return 0
  while [[ $text == *"$own"* ]]; do text="${text%%"$own"*}${text#*"$own"}"; done; text="${text//\/dev\/null/}"
  [[ $text =~ $TRY_AWAY ]] && { WHY="it names a folder outside of the project"; return 0; }
  while IFS= read -r w; do todo+=("$w"); done < <(try_words "$c"); try_tools "$c"; try_code "$c"
  while [ "${#todo[@]}" -gt 0 ]; do
    [ "$n" -lt 40 ] || { WHY="it starts more files than could be looked through"; return 0; }
    w="${todo[0]}"; todo=("${todo[@]:1}"); w="${w#./}"; cut=0; [[ $CODE == *" $w "* ]] && cut=1; case "$w" in "~/"*) w="$TRY_DIR/home/${w#"~/"}" ;; esac
    case "$w" in /*) f="$w" ;; *) f="$TRY_CWD/$w"; [ -f "$f" ] || f="$TRY_DIR/copy/$w" ;; esac
    x="$f"; case "$f" in *akefile|*.mk|*ustfile|*/package.json) x="$f$CALLED" ;; esac
    [ -f "$f" ] && [[ $seen != *$'\n'"$x"$'\n'* ]] || continue
    seen+="$x"$'\n'; n=$((n + 1)); text=""
    # only what is run or read as a program: a text that is handed over may say what it likes
    case "$f" in
      *akefile|*.mk|*ustfile|*/package.json) try_rules "$f" ;;
      *.sh|*.py|*.js|*.mjs|*.cjs|*.ts|*.rb|*.pl|*.ps1) cut=1 ;;
      *) [ "$cut" = 1 ] || { IFS= read -r -n 2 text < "$f" 2>/dev/null; [ "$text" = '#!' ] || continue; cut=1; } ;;
    esac
    # read ends well at a zero byte and at its limit only: then this is not all of it. A box holds such a program, nothing else does
    if [ "$cut" = 1 ] && IFS= read -r -d '' -n 200000 text < "$f"; then
      [ "${#BOX[@]}" -gt 0 ] || { WHY="${f##*/} cannot be looked through to its end"; return 0; }
      [ "${#text}" -ge 200000 ] || text=""
    fi
    while IFS= read -r w; do
      [[ $w =~ ^[[:space:]]*(#|//) ]] && continue
      try_bare "$w"; [[ $w =~ $TRY_OUT || $BARE =~ $TRY_OUT || ( ${#BOX[@]} = 0 && ( $w =~ $TRY_RM || $BARE =~ $TRY_RM ) ) ]] && { WHY="${f##*/} has a command in it that may reach out of the folder"; return 0; }
      try_tools "$w"; [[ $w == */* ]] && try_code "$w"
      if [[ $f == *.py && $w =~ ^[[:space:]]*(from|import)[[:space:]]+([A-Za-z0-9_.]+) ]]; then x="${BASH_REMATCH[2]}"; x="${x//./$'/'}.py"; todo+=("$x"); [[ $f == "$TRY_CWD/"*/* ]] && { x="${f%/*}/$x"; todo+=("$x"); }; fi
      [[ $w == *[/.]* ]] || continue
      while IFS= read -r x; do [[ $x == *[/.]* ]] || continue; todo+=("$x"); case "$f" in *js|*.ts) todo+=("${f%/*}/${x#./}" "${f%/*}/${x#./}.js" "${f%/*}/${x#./}.ts") ;; esac; done < <(try_words "$w")
    done <<< "$text"
  done
  return 1
}
try_place() {  # try_place NEW OLD...: in the lines L, the skill's own folder as Claude Code has it, when CLAUDE_CONFIG_DIR names another one than ~/.claude
  local i a o was to="$1"; shift; [ -n "$OLD" ] || return 0
  for was in "$@"; do for i in "${!L[@]}"; do a="${L[$i]}"; o=""; while [[ $a == *"$was"* ]]; do o+="${a%%"$was"*}$to"; a="${a#*"$was"}"; done; L[$i]="$o$a"; done; done
}
try_private() {  # try_private DIR: is DIR the home folder, .claude or the folder CLAUDE_CONFIG_DIR names, does it hold one of them, or lie in one of the last two? Asked of the disk, so that a link, a short name or other capitals change nothing
  local d p t c
  WHY="this folder is your home folder, holds it, or belongs to ~/.claude, and those are never copied"
  for d in "$H" "$D" "${CLAUDE_CONFIG_DIR:-}"; do
    [ -n "$d" ] && [ -d "$d" ] || continue
    p="$(cd -P "$d" 2>/dev/null && pwd)" || return 0
    t=""                                                  # is it found under DIR, by the last parts of its path? A link in DIR does not count: the copy takes it away
    while :; do
      c="${1%/}/$t"; c="${c%/}"; [ "$c/" -ef "$d" ] && { [ -z "$t" ] || [ ! -L "$c" ]; } && return 0
      [ -n "$p" ] || break; t="${p##*/}${t:+/$t}"; p="${p%/*}"
    done
  done
  p="$(cd -P "$1" 2>/dev/null && pwd)" || return 0
  while [ -n "$p" ]; do
    for d in "$D" "${CLAUDE_CONFIG_DIR:-}"; do [ -n "$d" ] && [ "$p" -ef "$d" ] && return 0; done
    p="${p%/*}"
  done
  return 1
}
try_cp() {  # try_cp FROM TO: a copy with the links as links. In Git Bash cp puts what lies behind a link in its place, ~/.claude too: when a link leads out of FROM there, every link is left out
  local from r t out=0 l=()
  from="$(cd -P "$1" 2>/dev/null && pwd)" && [ -n "$from" ] || return 1      # FROM can be a link itself, and find does not look into one
  case "${OSTYPE:-}" in msys*|cygwin*)
    r="$(readlink -f "$from")"; [ -n "$r" ] || out=1; while IFS= read -r t; do [[ $t/ == "$r/"* ]] || out=1; done < <(find "$from" -type l -exec readlink -f {} + 2>/dev/null) ;;
  esac
  [ "$out" = 1 ] || { cp -R "$from/." "$2/" 2>/dev/null; return 0; }
  while IFS= read -r t; do l+=("--exclude=$t"); TRY_GONE+=" ${t##*/}"; done < <(cd "$from" && find . -type l 2>/dev/null)
  (cd "$from" && tar --anchored --no-wildcards ${l[@]+"${l[@]}"} -cf - . 2>/dev/null) | tar -xf - -C "$2" 2>/dev/null; return 0
}
try_clones() {  # does this disk clone a folder: at once, with no room taken, and writing to it does not reach the real files? A Mac's does, for a folder on the same one
  [[ $OSTYPE == darwin* ]] || return 1
  local at; at="$(df -P "$1" | awk 'NR == 2 { print $1 }')"
  [ "$at" = "$(df -P "$TRY_DIR" | awk 'NR == 2 { print $1 }')" ] && mount | grep -q "^$at on .* (apfs[,)]"
}
try_git() {  # try_git DIR KB: the git folder DIR as that of the copy. One of over KB with its last 50 commits and without their large files, read by git itself. Objects borrowed from the real one would get a new time when a step writes the same, unless a sandbox keeps the step out
  local size x u="file://$R"; [[ $R == /* ]] || u="file:///$R"
  size="$(du -sk "$1" 2>/dev/null)"; size="${size%%[!0-9]*}"
  if [ "${size:-0}" -le "$2" ]; then mkdir "$TRY_DIR/copy/.git" && try_cp "$1" "$TRY_DIR/copy/.git"; return; fi
  if try_clones "$1"; then cp -Rc "$1" "$TRY_DIR/copy/.git"; return; fi
  # behind bwrap nothing can write to the real folder, so there the objects can be borrowed, and none is missing
  try_box; x="$(du -sk "$1/objects" 2>/dev/null)"; x="${x%%[!0-9]*}"
  if [ "${BOX[0]:-}" = bwrap ] && [ $((size - ${x:-0})) -le "$2" ]; then
    mkdir -p "$TRY_DIR/copy/.git/objects/info" && printf '%s\n' "$1/objects" > "$TRY_DIR/copy/.git/objects/info/alternates" || return 1
    for x in "$1"/* "$1"/.[!.]*; do [ "${x##*/}" = objects ] || [ ! -e "$x" ] || cp -R "$x" "$TRY_DIR/copy/.git/" 2>/dev/null || return 1; done
    return 0
  fi
  : > "$TRY_DIR/partial"; git clone -q --bare --template= --depth 50 --filter=blob:limit=100k --upload-pack "git -c uploadpack.allowFilter=true upload-pack" "$u" "$TRY_DIR/copy/.git" 2>/dev/null || return 1
  size="$(du -sk "$TRY_DIR/copy/.git")"; [ "${size%%[!0-9]*}" -le "$2" ]
}
try_large() {  # the copy of a project over the limit, in the background. $TRY_DIR/why says why not, rest lists the files left out, and partial is there when a part of the project is missing
  local to="$TRY_DIR/copy" st=(stat -c '%s %n') at left="$TRY_KB" types=(\( -type f -o -type l \))
  [ "$(find "$R" 2>/dev/null | head -n 200001 | wc -l)" -le 200000 ] || { echo "the project has over 200,000 files" > "$TRY_DIR/why"; return 1; }
  if try_clones "$R"; then cp -Rc "$R/." "$to/" 2>/dev/null || : > "$TRY_DIR/partial"; return 0; fi
  [[ $OSTYPE != darwin* ]] || st=(stat -f '%z %N')
  if [ -d "$R/.git" ]; then try_git "$R/.git" $((TRY_KB / 2)) || { echo "its git folder could not be copied" > "$TRY_DIR/why"; return 1; }; at="$(du -sk "$to")"; left=$((left - ${at%%[!0-9]*})); fi
  # the smallest files first, so that what is left out is little in number and seldom a program
  cd "$R" && set -o pipefail || return 1
  case "$OSTYPE" in msys*|cygwin*) types=(-type f); find . -path ./.git -prune -o -type l -print > "$TRY_DIR/rest" ;; esac      # a link would be unpacked there as a copy of what lies behind it
  { find . -path ./.git -prune -o -type d -print0
    find . -path ./.git -prune -o "${types[@]}" -print0 | xargs -0 "${st[@]}" 2>/dev/null | LC_ALL=C sort -n |
      LC_ALL=C awk -v max="$left" -v rest="$TRY_DIR/rest" '{ kb += int($1 / 1024) + 4; sub(/^[0-9]+ /, ""); if (kb <= max) print; else print >> rest }' | tr '\n' '\0'
  } | tar --no-recursion --null -T - -cf - 2>/dev/null | tar -xf - -C "$to" 2>/dev/null || : > "$TRY_DIR/partial"
  return 0
}
try_wait() {  # try_wait PID SECONDS -> RC, late when it had to be stopped
  local i=0
  while kill -0 "$1" 2>/dev/null && [ "$i" -lt $(($2 * 5)) ]; do sleep 0.2; i=$((i + 1)); done
  if kill -0 "$1" 2>/dev/null; then win_stop "$1" || { kill -TERM -- "-$1" 2>/dev/null; sleep 0.3; kill -KILL -- "-$1" 2>/dev/null; }; wait "$1" 2>/dev/null; RC=late
  else wait "$1"; RC=$?; fi
}
try_links() {  # a link that leads out of the copy is taken away: writing through it would reach the real file
  local l t
  while IFS= read -r -d '' l; do
    t="$(readlink "$l")"; case "$t" in /*|[A-Za-z]:*) ;; *) t="$(cd "${l%/*}" 2>/dev/null && cd "$(dirname "$t")" 2>/dev/null && pwd -P)"; [[ $t/ == "$TRY_DIR/copy/"* ]] && continue ;; esac
    rm "$l" 2>/dev/null; TRY_GONE+=" ${l##*/}"
  done < <(find "$TRY_DIR/copy" -type l -print0 2>/dev/null)
}
try_copy() {  # makes TRY_DIR/copy, the project as it stands, and TRY_DIR/home with the draft as the skill it will be
  local g common l size r
  while IFS= read -r l; do try_clean "$l" 1; done < <(find "${TMPDIR:-/tmp}/" -maxdepth 1 -type d -name 'si-try.??????' -mmin +1440 2>/dev/null)      # a try that was given up yesterday
  TRY_DIR="$(mktemp -d "${TMPDIR:-/tmp}/si-try.XXXXXX")" && TRY_DIR="$(cd -P "$TRY_DIR" && pwd)" || return 1
  mkdir -p "$TRY_DIR/copy" "$TRY_DIR/home/.claude/skills" "$TRY_DIR/tmp"
  try_box; [ "${#BOX[@]}" -gt 0 ] || { WHY="$NOBOX"; return 1; }
  size="$(du -sk "$R" 2>/dev/null)"; size="${size%%[!0-9]*}"
  TRY_GONE=""
  if [ "${size:-0}" -le "$TRY_KB" ]; then try_cp "$R" "$TRY_DIR/copy" || return 1
  else
    { set -m; try_large < /dev/null > /dev/null 2>&1 & set +m; } 2>/dev/null      # the bash of a Mac sometimes says that a job has its group already
    try_wait $! "$TRY_SECS"; [ "$RC" != late ] || { WHY="the project is over 500 MB, and its copy took over $TRY_SECS seconds"; return 1; }
    [ "$RC" = 0 ] || { WHY="the copy could not be made"; read -r WHY < "$TRY_DIR/why"; return 1; } 2>/dev/null
  fi
  if [ -f "$R/.git" ]; then                               # a worktree: its .git only points at the real repository, where a tag or commit must not land
    g="$(git -C "$R" rev-parse --absolute-git-dir 2>/dev/null)"; common="$(cd "$R" && cd "$(git rev-parse --git-common-dir 2>/dev/null)" && pwd)"
    [ -n "$g" ] && [ -d "$common" ] || { WHY="its git folder was not found"; return 1; }
    try_private "$common" && return 1
    rm -f "$TRY_DIR/copy/.git" && try_git "$common" "$TRY_KB" && [ ! -f "$TRY_DIR/copy/.git/shallow" ] && rm -f "$TRY_DIR/copy/.git/HEAD" "$TRY_DIR/copy/.git/index" && cp "$g/HEAD" "$g/index" "$TRY_DIR/copy/.git/" 2>/dev/null
    [ -d "$TRY_DIR/copy/.git/worktrees" ] && rm -r "$TRY_DIR/copy/.git/worktrees" < /dev/null 2>/dev/null
  fi
  chmod -R u+rwX "$TRY_DIR/copy" 2>/dev/null      # a read-only folder in it could not be deleted afterwards
  try_links      # before git is used here: .git, or its config, can be such a link
  if [ -d "$TRY_DIR/copy/.git" ]; then      # in the sandbox too: its files can name the real ones, and git starts programs that its settings name
    # core.worktree can name the real folder; what was left out of the copy is not deleted; and no remote is left
    try_in bash -c 'cd "$1" || exit; g() { git --git-dir=.git "$@"; }
      g config --unset-all core.worktree; g config core.hooksPath /dev/null; g config core.bare false
      [ -f .git/index ] || git reset -q --mixed
      [ ! -s "$2" ] || git ls-files -z -d | git update-index -z --skip-worktree --stdin
      g remote | while IFS= read -r r; do g config --replace-all "remote.$r.url" none:; g config --unset-all "remote.$r.pushurl"; done' bash "$TRY_DIR/copy" "$TRY_DIR/rest" > /dev/null 2>&1
    [ "$(cd "$TRY_DIR/copy" && git rev-parse --absolute-git-dir 2>/dev/null)" -ef "$TRY_DIR/copy/.git" ] || { WHY="its git folder could not be copied"; return 1; }
  fi
  cp -R "$DRAFT" "$TRY_DIR/home/.claude/skills/$NAME" && TRY_CWD="$TRY_DIR/copy"
}
# A step runs only in a sandbox. Without one, looking a command through does not hold it: git's own files, a link, PATH or a file that a script reads can lead back to the real project (experiment 323)
NOBOX="there is no sandbox here, and without one they could reach the real project"
# On a Mac the settings, the clipboard, the volume or an app are changed by other programs of the system, which no rule for files holds: a step may talk to none of them but those that say who the user is, keep the log and check a certificate
TRY_MACH='(deny appleevent-send)(deny lsopen)(deny mach-lookup)(allow mach-lookup (global-name "com.apple.system.opendirectoryd.libinfo") (global-name "com.apple.system.opendirectoryd.membership") (global-name "com.apple.system.logger") (global-name "com.apple.logd") (global-name "com.apple.system.notification_center") (global-name "com.apple.trustd.agent"))'
try_socks() {  # SOCK = for bwrap: nothing stands where a program of this system listens, such as Docker or the message bus. Looked up right before each start, because they come and go
  local s l=(); SOCK=(); [ "${BOX[0]:-}" = bwrap ] || return 0      # a Mac's rule against the network holds sockets too
  while IFS= read -r s; do [ -S "$s" ] && [[ $s != "$TRY_DIR/"* ]] && l+=("$s"); done < <(find /run -maxdepth 4 -type s 2>/dev/null; find /tmp -maxdepth 2 -type s 2>/dev/null; sed -n 's/^\([^ ]* *\)\{7\}\//\//p' /proc/net/unix 2>/dev/null)
  [ "${#l[@]}" -gt 0 ] || return 0
  while IFS= read -r s; do SOCK+=(--ro-bind /dev/null "$s"); done < <(realpath "${l[@]}" 2>/dev/null | LC_ALL=C sort -u)
  [ "${#SOCK[@]}" -gt 0 ]      # some are there and cannot be named: no sandbox
}
try_in() {  # try_in COMMAND: one of the script's own, held like a step. A socket that went away meanwhile keeps bwrap from starting; then it is looked up again
  local SOCK n rc on="$TRY_DIR/tmp/.si-on"
  for n in 1 2 3 4 5 6; do
    rm -f "$on" 2>/dev/null; try_socks || return 1
    "${BOX[@]}" "${SOCK[@]+"${SOCK[@]}"}" bash -c ': > "$0"; exec "$@"' "$on" "$@"; rc=$?
    [ -e "$on" ] && { rm -f "$on"; return "$rc"; }
  done
  return 1
}
try_box() {  # BOX = what keeps a step from the network and from every folder but the copy; empty where the system has none, or one that does not start or does not hold
  BOX=()
  if [ -x /usr/bin/sandbox-exec ]; then BOX=(/usr/bin/sandbox-exec -p "(version 1)(allow default)(deny network*)(deny file-write*)(allow file-write* (subpath \"$TRY_DIR/copy\") (subpath \"$TRY_DIR/home\") (subpath \"$TRY_DIR/tmp\") (subpath \"/dev\"))$TRY_MACH")
  elif command -v bwrap > /dev/null 2>&1; then BOX=(bwrap --ro-bind / / --dev /dev --proc /proc --bind "$TRY_DIR/copy" "$TRY_DIR/copy" --bind "$TRY_DIR/home" "$TRY_DIR/home" --bind "$TRY_DIR/tmp" "$TRY_DIR/tmp" --unshare-net --die-with-parent); fi
  [ "${#BOX[@]}" = 0 ] || try_in true > /dev/null 2>&1 || BOX=()
  # one that starts and holds nothing is none: what it should keep a step from writing is there
  if [ "${#BOX[@]}" -gt 0 ]; then rm -f "$TRY_DIR/held"; "${BOX[@]}" sh -c ': > "$1"' sh "$TRY_DIR/held" > /dev/null 2>&1; [ ! -e "$TRY_DIR/held" ] || BOX=(); fi
  [ -s "$TRY_DIR/rest" ] || return 0
  # bwrap shows the files that were left out in their place, where nothing can write to them. Without it, or with many of them, a part of the project is missing
  local L=() f with=(); read_lines "$TRY_DIR/rest"
  if [ "${BOX[0]:-}" = bwrap ] && [ "${#L[@]}" -le 200 ]; then
    for f in "${L[@]}"; do with+=(--ro-bind "$R/${f#./}" "$TRY_DIR/copy/${f#./}"); done
    "${BOX[@]}" "${with[@]}" true > /dev/null 2>&1 && { BOX+=("${with[@]}"); return 0; }
  fi
  : > "$TRY_DIR/partial"
}
try_unboxed() {  # try_unboxed /proc/sys: no step ran, for want of a sandbox. On a Linux that can have one: a sentence for the user, and how to get it
  local v how="" say="docs/limits.md of the plugin says how"
  [[ ${OSTYPE:-} == linux* && ! -e /.dockerenv && ! -e /run/.containerenv ]] || return 0
  for v in user/max_user_namespaces kernel/unprivileged_userns_clone; do [ -f "$1/$v" ] && read -r v < "$1/$v" && [ "$v" = 0 ] && return 0; done      # the kernel lets nobody make one
  command -v bwrap > /dev/null 2>&1 || how="install the package bubblewrap"
  v=0; [ -f "$1/kernel/apparmor_restrict_unprivileged_userns" ] && read -r v < "$1/kernel/apparmor_restrict_unprivileged_userns"
  [ "$v" != 1 ] || how+="${how:+, and }load an AppArmor profile for bwrap"
  [ -z "$how" ] || echo "Tell the user in one short sentence: the steps of new skills are not tried here, because that needs a sandbox; to have one, $how ($say)."
}
try_sum() { find "$DRAFT" -type f | LC_ALL=C sort | while IFS= read -r f; do printf '%s ' "${f#"$DRAFT"}"; git hash-object --no-filters "$f"; done | git hash-object --stdin; }      # one sum for every file of the draft and its name
try_clean() {  # try_clean FOLDER [TRIES]: for about a second, because on Windows a program that was just stopped can still have a file there. LEFT: what stayed all the same, unless TRIES are given
  local i="${2:-11}"
  case "$1" in */si-try.??????) ;; *) return 0 ;; esac
  while [ -d "$1" ] && ! rm -r "$1" < /dev/null 2>/dev/null; do i=$((i - 1)); [ "$i" -gt 0 ] || { [ -n "${2:-}" ] || LEFT="$1"; break; }; sleep 0.1; done
  return 0
}
try_run() {  # try_run COMMAND -> RC, OUT (the last lines): in the copy, with a clean environment, nothing on stdin and TRY_SECS to finish
  local SOCK n e=() v p="$TRY_DIR/step" at="$TRY_DIR/tmp/.si-cwd" on="$TRY_DIR/tmp/.si-on"      # step.* lie where a boxed step cannot write; only the folder it ends in comes from inside
  for v in PATH LANG LC_ALL SYSTEMROOT SystemRoot WINDIR COMSPEC PATHEXT MSYSTEM PROGRAMFILES JAVA_HOME; do [ -n "${!v:-}" ] && e+=("$v=${!v}"); done
  # tools that live in the real home folder are found there
  for v in PYENV_ROOT:.pyenv NVM_DIR:.nvm CARGO_HOME:.cargo RUSTUP_HOME:.rustup GOPATH:go ASDF_DATA_DIR:.asdf VOLTA_HOME:.volta RBENV_ROOT:.rbenv; do [ -d "$H/${v#*:}" ] && e+=("${v%%:*}=$H/${v#*:}"); done
  e+=("HOME=$TRY_DIR/home" "USERPROFILE=$TRY_DIR/home" "TMPDIR=$TRY_DIR/tmp" "TEMP=$TRY_DIR/tmp" "TMP=$TRY_DIR/tmp" TERM=dumb NO_COLOR=1 GIT_TERMINAL_PROMPT=0 GIT_ALLOW_PROTOCOL=none GIT_PAGER=cat PAGER=cat GIT_EDITOR=true EDITOR=true
      GIT_AUTHOR_NAME=try GIT_AUTHOR_EMAIL=try@example.com GIT_COMMITTER_NAME=try GIT_COMMITTER_EMAIL=try@example.com http_proxy=http://127.0.0.1:9 https_proxy=http://127.0.0.1:9 HTTP_PROXY=http://127.0.0.1:9 HTTPS_PROXY=http://127.0.0.1:9 ALL_PROXY=http://127.0.0.1:9)
  rm -f "$p.sh" "$p.out" "$at" 2>/dev/null                # a step may have put a link there
  printf '%s\n' ": > '$on'" "$1" "si_rc=\$?; pwd > '$at'; exit \$si_rc" > "$p.sh"
  for n in 1 2 3 4 5 6; do
    rm -f "$on" 2>/dev/null; try_socks
    { set -m
    ( cd "$TRY_CWD" && exec env -i "${e[@]}" "${BOX[@]+"${BOX[@]}"}" "${SOCK[@]+"${SOCK[@]}"}" bash "$p.sh" ) > "$p.out" 2>&1 < /dev/null &
    set +m; } 2>/dev/null; try_wait $! "$TRY_SECS"
    # again when bwrap did not start, see try_in. A step that did start is never run twice
    [ ! -e "$on" ] && [ "${BOX[0]:-}" = bwrap ] && [[ $(head -c 7 "$p.out" 2>/dev/null) == "bwrap: " ]] || break
    RC=none
  done
  rm -f "$on" 2>/dev/null
  OUT="$(grep -v xcrun "$p.out" 2>/dev/null | tail -n 4 | cut -c1-300)"
  if [ -f "$at" ] && [ ! -L "$at" ]; then IFS= read -r v < "$at"; [[ $v/ == "$TRY_DIR/copy/"* && -d $v ]] && TRY_CWD="$v"; fi
}
try_excused() {  # after a step failed: was it only for want of what the copy does not have? WHY says what
  local v all; all="$(tail -c 20000 "$TRY_DIR/step.out" 2>/dev/null | grep -v xcrun)"
  [[ $all =~ (Operation\ not\ permitted|Read-only\ file\ system|[Cc]ould\ not\ resolve|ENOTFOUND|ECONNREFUSED|Connection\ refused|127\.0\.0\.1:9|Network\ is\ unreachable|transport\ .none.\ not\ allowed|helper\ application|[Cc]onnection\ (invalid|interrupted)|XPC|com\.apple\.) ]] && { WHY="it wanted something outside of the copy"; return 0; }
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
    case "$line" in "") infront=0 ;; "Not settled:"*|"#"*) infront=2 ;; esac
    [ "$infront" = 1 ] && INPUTS+=" $line"
    [ "$infront" = 0 ] && [ "$n" -ge 0 ] && [ -n "$line" ] && { ST[$n]+=" $line"; try_spans "$n" "$line"; }
  done
  [ "$hasname$hasdesc" = 11 ] && HEAD_OK=1
}
try_spans() {  # try_spans N TEXT: the `code` in a step's text that is a command goes into SC[N]
  local rest="$2" span before say w a run go='([Rr]un|[Ee]xecute|[Ss]tart|[Cc]all|[Tt]hen|:)[[:space:]]*$' set='^[A-Za-z_][A-Za-z0-9_]*=("[^"]*"|'"'[^']*'"'|[^'"$SP"'"]*)['"$SP"']+' first='^(\./|~/|[a-z]|<[a-z])[]A-Za-z0-9_./~<>[-]*$' re='(^|[[:space:](])([Rr]un|[Ee]xecute|[Ss]tart|[Cc]all|[Uu]se|[Ww]ith|[Tt]hen|[Vv]ia|[Bb]y|and|or)[[:space:]]*$'
  before=""
  while [[ $rest == *\`*\`* ]]; do
    before+="${rest%%\`*}"; rest="${rest#*\`}"; span="${rest%%\`*}"; rest="${rest#*\`}"
    run=0; [[ $before =~ $re || $before =~ :[[:space:]]*$ || $before =~ ^[[:space:]]*$ ]] && run=1
    say="$before"; before=" x"
    w="${span%%[[:space:]]*}"
    a="$span"; while [[ $a =~ $set ]]; do a="${a#"${BASH_REMATCH[0]}"}"; w="${a%%[[:space:]]*}"; done
    w="${w%;}"
    if [[ ! $w =~ $first ]]; then [ "$run" = 1 ] && [[ $span =~ [][\>\;\|\&\(\)\{\}\"\'\$\`] ]] || continue; SC[$1]+="${SC[$1]:+$'\x02'}$span"; continue; fi      # it says to run it, and it has signs of the shell in it
    if [ "$span" = "$w" ]; then [ "$run" = 1 ] && { if [[ $w == */* ]]; then if [ -e "$HERE/$w" ]; then [ -f "$HERE/$w" ] && [ -x "$HERE/$w" ]; else [[ $w != */ && $say =~ $go ]]; fi; else type -P "$w" > /dev/null; fi; } || continue      # one word: a command only where the text says to run it, and no file that is only read
    else type -P "$w" > /dev/null || [ "$run" = 1 ] || continue; fi
    SC[$1]+="${SC[$1]:+$'\x02'}$span"
  done
}
mode_try_skill() {  # and what could not be removed is said last
  local LEFT="" rc; try_skill "$@"; rc=$?
  [ -z "$LEFT" ] || echo "Tell the user in one line: a copy of the project made for this trial could not be deleted. It is in $LEFT and can be deleted by hand; a trial after a day tries it again."
  return "$rc"
}
try_skill() {  # try-skill NAME [--with input=value]... [--next] [--ok] [--session ID]
  local NAME="${1:-}" sid="" next=0 okd=0 asked=0 WAS="" given=() new=() a V N R DRAFT L=() ST=() SC=() RAN=() FORMS=() INPUTS="" HEAD_OK n c k v bad="" MISS WHY OUT RC state notes=() todo=() at=0 hand=-1 TRY_DIR="" TRY_CWD="" TRY_GONE="" mode sum rec=1 changed=0 BOX=()
  [ $# -gt 0 ] && shift
  while [ $# -gt 0 ]; do case "$1" in --with) given+=("${2:-}"); shift ;; --next) next=1 ;; --ok) okd=1 ;; --asked) asked=1 ;; --session) clean_id "${2:-}"; sid="$ID"; shift ;; *) echo "Use: si.sh try-skill <name> [--with <input>=<value>]... [--next] [--ok] [--asked] [--session ID]"; return 2 ;; esac; shift; done
  [ -z "${CLAUDE_CODE_SESSION_ID:-}" ] || { clean_id "$CLAUDE_CODE_SESSION_ID"; sid="$ID"; }
  [[ $NAME =~ ^[a-z0-9][a-z0-9-]*$ ]] || { echo "Not tried: a skill's name has small letters, digits and hyphens only."; return 2; }
  DRAFT="$SI/drafts/$NAME"; state="$SI/drafts/.$NAME.try"
  [ -f "$DRAFT/SKILL.md" ] || { echo "Not tried: write the draft to $SHOW/self-improve/drafts/$NAME/SKILL.md first."; return 1; }
  [ ! -e "$D/skills/$NAME" ] || { echo "Not tried: there is a skill $NAME already. Fix that one, or choose another name."; return 1; }
  note_off "$sid" "$HERE" "$asked" || return 0
  load_settings; setting mode auto; mode="$V"
  [ -z "$(find "$DRAFT" ! -type f ! -type d 2>/dev/null)" ] || { echo "Not tried: the draft has a link in it. Put the file itself there."; return 1; }
  sum="$(try_sum)"
  read_lines "$DRAFT/SKILL.md"; try_place "~/.claude/skills/$NAME/" "$SHOW/skills/$NAME/" "${SHOW// /\\ }/skills/$NAME/" "$D/skills/$NAME/"; try_steps      # in the copy the home folder has a .claude
  if [ "$okd" = 1 ] && [ -f "$state" ]; then              # tried before, shown, and agreed to
    try_read; [ "$at" = done ] && [ "$v" = "$sum" ] && { try_keep; return; }
    at=0; notes=()
  fi
  okd=0                                                   # an OK is for the draft as it was shown, and for no other
  if [ "$next" = 1 ]; then
    [ -f "$state" ] && try_read && [ -d "$TRY_DIR/copy" ] && [ "$v" = "$sum" ] || { echo "Not tried: there is no try of this draft to go on with, or the draft was changed since. Start again without --next."; return 1; }
    hand="$at"
  else
    new=("${given[@]+"${given[@]}"}"); if [ -f "$state" ]; then try_read; try_clean "$TRY_DIR"; rm "$state"; at=0; notes=(); given=("${new[@]+"${new[@]}"}"); fi
  fi
  # what can be seen without running anything
  [ "$HEAD_OK" = 1 ] || bad="its head needs \"name: $NAME\" and a description"
  [ -n "$bad" ] || [ "${#ST[@]}" -gt 0 ] || bad="it has no numbered steps"
  unset $(git rev-parse --local-env-vars 2>/dev/null)      # GIT_DIR and its like would lead git away from the copy
  repo_root "$HERE"
  for c in "$R" "$(cd "$R" 2>/dev/null && pwd -P)" "$H" "$(cygpath -w "$R" 2>/dev/null)" "$(cygpath -m "$R" 2>/dev/null)"; do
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
  for a in "${given[@]+"${given[@]}"}"; do [[ ${a#*=} =~ ^[A-Za-z0-9][A-Za-z0-9._/@:+\ -]*$ && ${a#*=} != *..* && ${a#*=} != *" -"* ]] || { echo "Not tried: the value of ${a%%=*} may have letters, digits, spaces and . _ / @ : + - only, and no switch."; return 1; }; done
  try_record "$sid" || rec=0
  if [ "$next" = 0 ]; then
    WHY="this is no project folder"
    if [ -z "$R" ] || try_private "$R" || ! { WHY="the copy could not be made"; try_copy; }; then
      try_clean "$TRY_DIR"; TRY_DIR=""; notes=("none of its steps: $WHY"); at="${#ST[@]}"
    fi
  fi
  if [ -n "$TRY_DIR" ]; then
    try_box; if [ "${#BOX[@]}" = 0 ]; then try_clean "$TRY_DIR"; TRY_DIR=""; WHY="$NOBOX"; notes+=("the rest of its steps: $WHY"); at="${#ST[@]}"; fi
  fi
  [ "$next" = 1 ] && changed=1
  # how to get a sandbox is said once, and again only after one was there and is gone
  local bare="" once="$SI/drafts/.unboxed"; if [ "${#BOX[@]}" -gt 0 ]; then [ ! -f "$once" ] || rm "$once"; elif [ "$WHY" = "$NOBOX" ] && [ ! -f "$once" ]; then bare="$(try_unboxed /proc/sys)"; fi
  local verb='(^|[^A-Za-z])([Ss]et|[Ee]dit|[Cc]hange|[Ww]rite|[Aa]dd|[Aa]ppend|[Uu]pdate|[Mm]ove|[Rr]ename|[Cc]opy|[Bb]ump|[Pp]ut|[Rr]eplace|[Rr]emove|[Cc]reate|[Ff]ill|[Ii]nsert|[Rr]aise)([^A-Za-z]|$)' say='^(Tell|Ask|Check|Confirm|Stop|Look|Before|Report|Say)([^A-Za-z]|$)' how='(:|[Rr]un|[Ww]ith|[Uu]se|[Uu]sing|[Bb]y|[Vv]ia)[[:space:]]*$'
  for (( n = at; n < ${#ST[@]}; n++ )); do
    k="${ST[$n]%%\`*}"
    if [ "$hand" != "$n" ] && [[ $k =~ $verb && ! $k =~ $say && ( -z ${SC[$n]} || ! $k =~ $how ) ]]; then
      try_links; try_save "$n"
      echo "Step $((n + 1)) is yours: \"${ST[$n]:0:300}\""
      echo "Do what it changes in files, in this copy only: $TRY_DIR/copy   (nothing, if it changes no file). Then run the same command again with --next."
      return 0
    fi
    c="${SC[$n]}"
    while [ -n "$c" ]; do
      a="${c%%$'\x02'*}"; if [[ $c == *$'\x02'* ]]; then c="${c#*$'\x02'}"; else c=""; fi
      k="$a"; for v in "${given[@]+"${given[@]}"}"; do while [[ $a == *"<${v%%=*}>"* ]]; do a="${a%%"<${v%%=*}>"*}${v#*=}${a#*"<${v%%=*}>"}"; done; done
      if try_out "$a"; then notes+=("step $((n + 1)), \`${k%%$'\n'*}\`: $WHY"); continue; fi
      if ! try_known "$a" && ! try_known "$k"; then      # as the session ran it, value and all, or with another value
        [ "$rec" = 1 ] || { notes+=("step $((n + 1)), \`${k%%$'\n'*}\`: there is no record of what this session ran"); continue; }
        bad="step $((n + 1)) is not what worked: in this session \"$MISS\" was not run, or it failed, so it was not tried. ${WAS:+What worked was \"$WAS\". }Write the command as it worked"; break 2
      fi
      if [[ $a =~ \$\{?([A-Z][A-Z0-9_]{2,}) ]] && [[ $a != *"${BASH_REMATCH[1]}="* && ${BASH_REMATCH[1]} != HOME && ${BASH_REMATCH[1]} != PWD ]]; then notes+=("step $((n + 1)), \`${k%%$'\n'*}\`: it needs the variable ${BASH_REMATCH[1]}"); continue; fi
      try_run "$a"
      case "$RC" in
        0) try_looks "$k" || changed=1 ;;
        none) notes+=("step $((n + 1)), \`${k%%$'\n'*}\`: the sandbox did not start") ;;
        late) notes+=("step $((n + 1)), \`${k%%$'\n'*}\`: it was stopped after $TRY_SECS seconds") ;;
        *) if [ "$RC" = 1 ] && [ -z "$OUT" ] && [ "$changed" = 0 ] && try_looks "$k"; then :      # a look beforehand that found nothing
           elif [ "${#notes[@]}" -gt 0 ]; then notes+=("step $((n + 1)), \`${k%%$'\n'*}\`: it failed, and a step before it was not tried")
           elif try_excused || { [ -e "$TRY_DIR/partial" ] && WHY="it failed, and a part of the project, which is over 500 MB, was not in the copy"; }; then notes+=("step $((n + 1)), \`${k%%$'\n'*}\`: $WHY")
           else unproven "$OUT" && OUT="(its output looked like it held a secret, or could not be checked, and is left out)"; bad="step $((n + 1)), \`$a\`, ended with $RC in a fresh copy: ${OUT//$'\n'/ / }"; break 2; fi ;;
      esac
    done
  done
  while [[ $bad == *"$TRY_DIR/"* ]]; do bad="${bad%%"$TRY_DIR/"*}${bad#*"$TRY_DIR/"}"; done
  try_clean "$TRY_DIR"; TRY_DIR=""
  if [ -n "$bad" ]; then [ -f "$state" ] && rm "$state"; echo "Broken: $bad. Correct the draft and try again. If it cannot be put right, do not keep it, and tell the user in one line."; return 1; fi
  try_save done
  if [ "$mode" = ask ]; then
    echo "Tried: no step that was tried failed. Proposed: new skill $NAME. Show its text and wait; after the user agrees run this again with --ok."
    for a in "${notes[@]+"${notes[@]}"}"; do echo "Not tried: $a"; done
    try_say_bare; return 0
  fi
  try_keep && try_say_bare
}
try_say_bare() { [ -z "$bare" ] || { echo "$bare"; : > "$once"; }; return 0; }
try_save() { { printf '%s\n' "$1" "$sum" "$TRY_DIR" "$TRY_CWD" "$TRY_GONE"; for a in "${given[@]+"${given[@]}"}"; do printf 'with %s\n' "$a"; done; for a in "${notes[@]+"${notes[@]}"}"; do printf 'note %s\n' "$a"; done; } > "$state"; }
try_read() {  # sets at, v (the draft's sum then), the copy, given and notes
  local L=() l; read_lines "$state"; at="${L[0]:-0}"; v="${L[1]:-}"; TRY_DIR="${L[2]:-}"; TRY_CWD="${L[3]:-}"; TRY_GONE="${L[4]:-}"; notes=(); given=()
  for l in "${L[@]:5}"; do case "$l" in "with "*) given+=("${l#with }") ;; "note "*) notes+=("${l#note }") ;; esac; done
  [[ $at =~ ^[0-9]+$ || $at = done ]]
}
try_clear() {  # try_clear NAME: does $joined of try_keep hold no secret? Says why not; nothing is saved unchecked
  note_secret "$joined"
  case $? in
    0) echo "Not saved: $1 looks like it contains $KIND. Name where the value lives instead."; return 1 ;;
    2) echo "Not saved: the check for secrets did not answer, and nothing is saved unchecked. Tell the user in one line; /self-improve:doctor finds the cause."; return 1 ;;
  esac
  return 0
}
try_keep() {  # the draft becomes the skill, with a line for each step that was not tried
  local W=() L=() a joined KIND=""
  while IFS= read -r a; do                                # every file that goes with it, not only the text
    joined=""; ! IFS= read -r -d '' -n 200001 joined < "$a" || { echo "Not saved: ${a#"$DRAFT/"} is too large, or no plain text, so it cannot be checked for secrets."; return 1; }
    try_clear "${a#"$DRAFT/"}" || return 1
  done < <(find "$DRAFT" -type f)
  read_lines "$DRAFT/SKILL.md"; try_place "${SHOW// /\\ }/skills/$NAME/" "~/.claude/skills/$NAME/"; W=("${L[@]}")
  if [ "${#notes[@]}" -gt 0 ]; then W+=("" "Not tried when this skill was made:"); for a in "${notes[@]}"; do W+=("- $a"); done; fi
  printf -v joined '%s\n' "${W[@]}"
  try_clear "the skill" || return 1
  mkdir -p "$D/skills" && write_file "$DRAFT/SKILL.md" && mv "$DRAFT" "$D/skills/$NAME" || { echo "Not saved: $SHOW/skills/$NAME could not be written."; return 1; }
  a="tried in a copy, ${#notes[@]} commands not tried"
  [ "${#notes[@]}" = 0 ] || case "${notes[${#notes[@]}-1]}" in "none of its steps: "*|"the rest of its steps: "*) a="not tried: ${notes[${#notes[@]}-1]}" ;; esac      # no copy or no sandbox
  rm "$state" 2>/dev/null; today; [ -f "$LOG" ] || : > "$LOG"; add_line "$LOG" "- $T new skill $NAME: $a"
  echo "Saved: new skill $NAME -> $SHOW/skills/$NAME/SKILL.md"
  for a in "${notes[@]+"${notes[@]}"}"; do echo "Not tried: $a"; done
  [ "${#notes[@]}" = 0 ] || echo "Tell the user in one line which steps were not tried."
}
