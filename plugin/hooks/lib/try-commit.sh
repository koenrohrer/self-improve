# self-improve helper, one part: is a commit in a new skill the one that the session made, only written another way? si.sh loads it together with try.sh.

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

# A word in a commit's message is no program: git commit -m "oncall: open W50" starts no "open". But a later command can read a message back and
# run it (git log -1 --format=%s | sh). So the copy never gets such a message: the commit is run with one of the script's own, and only when the
# list of what reaches out finds nothing in the very command that is run then.
try_calm() {  # try_calm COMMAND -> CALM: the command with "a-message" in place of each message that is a plain text; fails when it has none
  local TEXTS c k text='("[^"$`\\]*"|'"'[^']*'"')' to='git +commit [^;&|"'"'"'`$[:cntrl:]]*(-[aqs]*m|--message)[[:space:]=]*'
  try_texts "$1"; c="$TEXTS"; CALM=""
  while [[ $c =~ $to$text ]]; do k="${BASH_REMATCH[0]%"${BASH_REMATCH[2]}"}"; c="${c%%"${BASH_REMATCH[0]}"*}${k}a-message${c#*"${BASH_REMATCH[0]}"}"; CALM="$c"; done
  [ -n "$CALM" ]
}
