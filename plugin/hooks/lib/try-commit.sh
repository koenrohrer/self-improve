# self-improve helper, one part: how texts in the commands of a new skill are read, such as a commit's message. si.sh loads it together with try.sh.

# The commit of a session differs from the skill's in ways that change nothing about whether the step works: Claude Code has its co-author
# written under the message, and hands a message of several lines over as a text of its own (<<). So of two commits the first line is compared.
try_open() {  # try_open TEXT: does TEXT end inside of quotes, or in doubt?
  local c="$1" k
  while [ -n "$c" ]; do
    k="${c%%[\"\'\\]*}"; c="${c:${#k}}"; [ -n "$c" ] || return 1
    [[ $c =~ ^(\\.|\"([^\"\\]|\\.)*\"|\'[^\']*\') ]] || return 0
    c="${c:${#BASH_REMATCH[0]}}"
  done
  return 1
}
try_texts() {  # try_texts COMMAND [ran] -> TEXTS: with a commit's message as -m "its first line" where it was handed over with <<. With "ran" any other text behind << becomes the byte 04: what it holds was no command
  local c="$1" k pre m mark q word body rest line nl=$'\n' old re='<<-?[[:blank:]]*(["'"'"'\\]?)([A-Za-z_][A-Za-z0-9_]*)["'"'"']?' cat='^(.*[[:space:]](-[aqs]*m|--message))[[:space:]=]*"\$\(cat[[:blank:]]*$' file='^(.*[[:space:]])(-F[[:blank:]]*-|--file[[:blank:]=]-)[[:blank:]]*$' end='^[[:space:]]*\)"(.*)$' git='(^|[;&|[:cntrl:]])[[:blank:]]*git +commit [^;&|]*$'
  TEXTS=""
  while [[ $c =~ $re ]]; do
    mark="${BASH_REMATCH[0]}"; q="${BASH_REMATCH[1]}"; word="${BASH_REMATCH[2]}"; pre="${c%%"$mark"*}"; rest="${c#*"$mark"}"; old="$TEXTS$c"
    line="${rest%%"$nl"*}"; body="${rest#*"$nl"}$nl"
    [[ $pre != *'<' && $rest == *"$nl"* && $nl$body == *"$nl$word$nl"* ]] || { TEXTS="$old"; return; }
    rest="$nl$body"; rest="${rest#*"$nl$word$nl"}"; rest="${rest%"$nl"}"; body="$nl$body"; body="${body%%"$nl$word$nl"*}"; body="${body#"$nl"}"; m="${body%%"$nl"*}"
    if [[ -n $m && $m != *[\"\$\`\\]* && ( -n $q || $body != *[\$\`\\]* ) ]]; then
      if [[ -z $line && $pre =~ $cat ]]; then k="${BASH_REMATCH[1]}"; if [[ $k =~ $git ]] && ! try_open "$TEXTS$k" && [[ $rest =~ $end ]]; then TEXTS+="$k \"$m\""; c="${BASH_REMATCH[1]}"; continue; fi
      elif [[ $pre =~ $file ]] && k="${BASH_REMATCH[1]}" && [[ $k =~ $git ]] && ! try_open "$TEXTS$k"; then TEXTS+="$k-m \"$m\"$line"; c="$nl$rest"; continue; fi
    fi
    { [ "${2:-}" = ran ] && ! try_open "$TEXTS$pre"; } || { TEXTS="$old"; return; }
    TEXTS+="$pre"$'\x04'"$line"; c="$nl$rest"
  done
  TEXTS+="$c"
}
try_form() {  # try_form COMMAND, as try_plain has it -> FORM: a commit by its switches and the first line of its message, other git commands without -q; empty when it is neither
  local s m="" all="" more="" w got=0 text='^("[^"$`\\]*"|'"'[^']*'"'|[A-Za-z0-9_.:/<>-]+)([[:space:]]+|$)'
  FORM=""
  if [[ $1 =~ ^git\ (push|switch|checkout|merge|pull|fetch|stash|branch|rm|reset|rebase)\  && $1 != *[\"\'\\]* ]]; then
    s=" ${1} "; s="${s// -q / }"; s="${s// --quiet / }"; s="${s# }"; FORM="${s% }"; return
  fi
  [[ $1 == 'git commit '* ]] || return 0
  s="${1#git commit }"; w=$'\\\n'; s="${s//"$w"/ }"; w=""; s="${s#"${s%%[![:space:]]*}"}"
  while [ -n "$s" ]; do
    if [[ $s =~ ^((-[aqs]*m|--message)[\ =]?|--trailer[\ =]) ]]; then
      w="${BASH_REMATCH[0]}"; s="${s#"$w"}"; [[ $s =~ $text ]] || return 0
      s="${s#"${BASH_REMATCH[0]}"}"; [[ $w == --trailer* ]] && continue
      [[ $w == -*a*m* && $w != --* ]] && all=" -a"
      [ "$got" = 1 ] && continue
      got=1; m="${BASH_REMATCH[1]}"; case "$m" in [\"\']*) m="${m:1:${#m}-2}" ;; esac
      m="${m%%$'\n'*}"; m="${m%"${m##*[![:space:]]}"}"; [ -n "$m" ] || return 0
    elif [[ $s =~ ^([^$SP\"\'\$\`\\\;\&\|\<\>\(\)]+)([[:space:]]+|$) ]]; then
      w="${BASH_REMATCH[1]}"; s="${s#"${BASH_REMATCH[0]}"}"
      case "$w" in -q|--quiet|-s|--signoff) ;; -a|--all|-aq|-qa) all=" -a" ;; *) more+=" $w" ;; esac
    else return 0; fi
  done
  [ "$got" = 0 ] || FORM="git commit$all$more -m $m"
}
try_alike() {  # try_alike STEP: has the session run STEP in another form, as FORMS has them? In a commit's message an input stands for one word, or for any words when a value with a blank in it was given
  local FORM r p k re='<[a-z][A-Za-z0-9 _-]*>' in='[A-Za-z0-9][A-Za-z0-9._/@:+-]*'
  try_form "$1"; [ -n "$FORM" ] || return 1
  if [[ $FORM != 'git commit'* ]]; then for r in "${FORMS[@]+"${FORMS[@]}"}"; do try_same "$FORM" "$r" && return 0; done; return 1; fi
  for k in "${given[@]+"${given[@]}"}"; do [[ $k == *' '* ]] && in='.+'; done
  p="$FORM"; for k in \\ . '*' '+' '?' '[' ']' '(' ')' '{' '}' '^' '$' '|'; do p="${p//"$k"/\\$k}"; done
  while [[ $p =~ $re ]]; do k="${BASH_REMATCH[0]}"; p="${p%%"$k"*}$in${p#*"$k"}"; done
  for r in "${FORMS[@]+"${FORMS[@]}"}"; do [[ $r =~ ^$p$ ]] && return 0; done
  return 1
}

# A word in a text is no program: git commit -m "oncall: open W50" starts no "open". Only plain texts of three commands are left out, and
# only where nothing can run them: a commit's message, and what echo or printf say. All else is compared as it stands.
try_said() {  # try_said COMMAND -> SAID: the command without those texts, for the lists of what reaches out
  local PART p q k s TEXTS to i j c text='("[^"$`\\]*"|'"'[^']*'"')'
  local own='(^|[^A-Za-z])(alias|enable|hash|function|eval|trap|exec|source|command|builtin|PATH|BASH_ENV|IFS)([^A-Za-z]|$)|\(\)' file='^([^>]*[^>[:space:]])[[:space:]]*>>?[[:space:]]*([A-Za-z0-9_][A-Za-z0-9_./-]*\.(md|markdown|txt|csv|tsv|rst|adoc))[[:space:]]*$'
  SAID="$1"; [[ $1 =~ $own ]] && return
  try_texts "$1"; try_parts "$TEXTS"; [[ $TEXTS != *'<<'* ]] || return 0
  s=""
  for (( i = 0; i < ${#PART[@]}; i++ )); do
    p="${PART[$i]}"; p="${p#"${p%%[![:space:]]*}"}"; q=""; c="$p"
    if [[ $p =~ ^git\ +commit\  ]]; then
      while [[ $c =~ [[:space:]](-[aqs]*m|--message)[[:space:]=]*$text ]]; do k="${BASH_REMATCH[0]}"; q+="${c%%"$k"*} -m \"\""; c="${c#*"$k"}"; done
      try_open "$q" || [[ $q$c == *[\|\<\`]* || $q$c == *'$('* ]] || p="$q$c"
    elif [[ $p =~ ^(echo|printf)[[:space:]] ]]; then
      while [[ $c =~ $text ]]; do k="${BASH_REMATCH[0]}"; q+="${c%%"$k"*}\"\""; c="${c#*"$k"}"; done; q+="$c"; to=""
      if [[ $q =~ $file ]]; then
        q="${BASH_REMATCH[1]}"; to="${BASH_REMATCH[2]##*/}"      # written to a file: nothing else in the same call may run that file
        for (( j = 0; j < ${#PART[@]}; j++ )); do k="${PART[$j]}"; k="${k#"${k%%[![:space:]]*}"}"; [[ $j = "$i" || $k =~ ^(echo|printf)[[:space:]] ]] && continue; [[ $k != *[\$\`\|\<]* && ( $k == 'git '* || ( $k != *"$to"* && $k != *[*?[]* ) ) ]] || q='$'; done
      fi
      [[ $q =~ ^(echo(\ +-[neE]+)*|printf)(\ +[]A-Za-z0-9_.,:=@%+/\"-]+)*\ *$ && ! $q =~ ^printf\ +- ]] && p="$q${to:+ > $to}"
    fi
    s+="$p"$'\n'
  done
  SAID="$s"
}
try_fed() {  # try_fed COMMAND: does it hand something to a program that runs what it is given? cat x.md | sh, sh < x.md, eval "$(cat x.md)"
  [[ $1 == *[\|\<\`]* || $1 == *'$('* ]] && [[ $1 =~ (^|[^A-Za-z0-9_.-])(bash|sh|zsh|dash|ksh|python[0-9.]*|node|ruby|perl|php|xargs|parallel|source|eval)([^A-Za-z0-9_.-]|$) ]]
}
