# self-improve helper, one part: in ask mode, what the user told changes only after their answer. si.sh loads it and says for which commands.

# ---------- the user's own lines in ask mode ----------
# A line marked "told by user" is changed or removed in ask mode only when
#   - the user's latest message itself asks for it: it names the line or its topic ("forget the note about ..."), or it is a bare
#     "undo that" and the line is the last one saved, or
#   - the command names their answer (--answer "yes, do that"): words of their latest message, which is not the first of the
#     session and no refusal, and it or the reply before it named the line.
# What the user wrote is read from Claude Code's own record of the session, and nothing of it is kept. That record can be switched
# off, and other apps have none here: there the answer is taken as given.
# In ask mode, about the words of a message as own_plain gives them; win/own.ps1 reads them from here. A yes to a new skill, what is no no
# though a word of one is in it, and what makes it none: a no, a wish, or other work behind an ok
SKILL_YES='(^| )(yes+|yep|yeah?|yeha|yup|(save|keep) (it|this|that|the (new )?skill)|happy with (it|that|this)) |^ ((oh|ah|hm+|hey|well|and|so|it|i|we|the|this|that|these|s|is|are|am|m|looks?|sounds?|seems?|all|very|really|quite|idea|call|one|to|go|me|by|for|with|skill|draft|text|thanks?|you|think|please|just|mir|das|ist|sieht|aus|danke|merci|great|nice|perfect|cool|good|fine|right|correct|lovely|excellent|awesome|super|like|love|works|makes sense|gut|stimmt|genau|prima|perfekt|parfait|bien) )*((yes+|yep|yeah|yup|ya|y|aye|ok|okay|okey|k|sure|ja+|jo|jep|jup|klar|gerne?|passt|einverstanden|mach das|oui|ouais|si|s[^a-z ]{1,2}|d accord|agreed?|approved?|lgtm|absolutely|affirmative|definitely|certainly|of course|go (ahead|for it)|do (it|that|so)|ship it|(save|keep|add|create|store) (it|that|this|them|as is|the (new )?(skill|draft))|let s (do|keep|save|add) (it|that|this)|please do|alright|all right|happy with (it|that|this)|👍[^ ]*|✅[^ ]*|👌[^ ]*) |(save|keep|add|create|store|please) $|(great|nice|perfect|cool|good|fine|right|correct|lovely|excellent|awesome|super|like|love|works|makes sense|gut|stimmt|genau|prima|perfekt|parfait|bien) ((oh|ah|hm+|hey|well|and|so|it|i|we|the|this|that|these|s|is|are|am|m|looks?|sounds?|seems?|all|very|really|quite|idea|call|one|to|go|me|by|for|with|skill|draft|text|thanks?|you|think|please|just|mir|das|ist|sieht|aus|danke|merci|great|nice|perfect|cool|good|fine|right|correct|lovely|excellent|awesome|super|like|love|works|makes sense|gut|stimmt|genau|prima|perfekt|parfait|bien) )*$)'
SKILL_MILD='((don[^a-z ]{0,3} ?t|do not) (forget to|see (any|a) (problem|issue)s?|mind)|(no|without|not? any) (problems?|worries|objections?|(more |further )?changes?|need to ask)|why not|nicht vergessen) '
SKILL_NO='^ (is|are|was|does|do (you|i|we|they)) | let me | (no|nope|nah|not|don[^a-z ]{0,3} ?t|never|stop|wait|hold|leave|cancel|skip|except|but|instead|later|without|unless|until|if|rather|maybe|change|rename|remove|drop|delete|forget|undo|shorter|shorten|first|nein|nicht|keine?[a-z]*|lass|aber|erst|warte|sp[^ ]{1,2}ter|non|pas|mais) |^ (ok|okay|k|sure|good|great|cool|fine|nice|thanks) (now|next|then|so|back|is|let s|lets|what|where|when|how|why|can|could) '
# A line the user told that was taken out: what makes a message no wish for it, one that says nothing but "bring it back", one that says it among other things, and a reply that offered it
BACK_NO=' i take (that|it) back | (don[^a-z ]{0,3} ?t|do not|never|not|no need to|without|if|unless|whether|why did you|did you|how did you|how do (i|you|we)|should (i|we)) ([^ ]+ )?(undo|revert|restore|bring|put|take|get|give|add|keep|need|want|remember|readd|re add|back) | keep (it|that|this) (out|gone|away|off|removed|deleted|that way|like that|as is|as it is) | (undo|revert|restore|back|again) ([^ ]+ )*(not|never|wait|stop|don[^a-z ]{0,3} ?t|nein|no wait|no don) | (undo|revert|restore|back) ([^ ]+ )*no $'
BACK_BARE='^ ((oops|whoops|oh|ah|no|wait|sorry|hmm?|ok|okay|yes|yeah|please|pls|actually|hey|and|now|can|could|would|you|i|d|like|to|just|go) )*(undo|revert|restore|unremove|(bring|put|take|get|want|give me)( (it|that|this|them|the|my|note|line|fact))* back)( (it|that|this|them|the|your|my|last|latest|one|change|edit|removal|deletion|note|line|fact|thing|back|in|again|please|pls|now|thanks|thank|you))* $| (undo|udno|revert|restore|reverse|reinstate|undelete|un delete|unremove|un remove|readd|re add) ((it|that|this|them)|((the|my|your)( last| latest)? (note|line|one|removal|deletion|change)))( $| (note|line|one|removal|deletion|change|and|then|please|pls|now|again|right|thanks|for|i) )| (put|bring|brign|get|want|have|give me|add|take)( me)? ((it|that|this|them)|(the|my|that|this) ([^ ]+ ){0,4}(note|line|one|address|entry|fact))( [^ ]+)? (back|again|in|restored) | (note|line|one) (back|restored)( please)? $| (keep|need|want) ((it|that|this|them)|(that|the|this|my) (note|line|one))( one| note| line)?( $| (please|after all|still|though|back|again|and|for|in) )| (note|line|one) (should|must|has to|needs to) stay | back (in )?with (it|that) | remember ((it|that|this|them)) again | wieder (rein|her|hin|hinzu)[^ ]* | (hol|bring|nimm|setz)[a-z]* ([^ ]+ )*zur[^ ]{1,2}ck | rem(ets|ettre|ettez) | undo( please| pls| now)? [^a-z]*$| ctrl z | (das|es) ([^ ]+ )?r[^ ]{1,2}ckg[^ ]{1,2}ngig '
BACK_SAID=' (undo|revert|restore|reverse|reinstate|return|readd|re add|again|wieder[a-z]*|zur[^ ]{1,2}ck|(bring|put|take|get|want|give me|add)( [^ ]+)* back|back in) '
BACK_OFFER=' (back|undo|undone|undoing|revert|reverted|restore|restored|again|zur[^ ]{1,2}ck|wieder) '
OWN_APP=""            # set by agent-save and import, never taken from outside
own_line() {  # told by the user, and not given to the team since: about such a line the team's word holds
  local shared='\([^()]*, told by user, shared with the team\)[[:space:]]*$'
  is_fact "$1" && [[ $1 == *", told by user"* && ! $1 =~ $shared ]]
}
own_shown() {  # own_shown LINE -> FT = its fact for a refusal; one that looks like it holds a secret, or could not be checked, is not repeated
  local -x SECRET_GUARD_IGNORE_SETTINGS=1
  fact_text "$1"; if unproven "$FT"; then FT="(not repeated: it looks like it holds a secret, or could not be checked)"; fi
}
own_short() {  # own_short TEXT: own_plain for a short one, without starting a program: on Windows each takes 40 ms. The bash of a Mac needs 100 ms for 500 characters this way, and 3 with programs. The characters are named one by one, because the bash of a Mac and Git Bash read a class or a range in ways of their own
  local LC_ALL=C k; local p=$'[] \t\n\r\v\f!"#$%&\'()*+,./:;<=>?@[^_`{|}~-]' u=ABCDEFGHIJKLMNOPQRSTUVWXYZ l=abcdefghijklmnopqrstuvwxyz
  N="${1//\\[nrt]/ }"; N="${N//\\/ }"; N="${N//$p/ }"
  for (( k = 0; k < 26; k++ )); do [[ $N != *"${u:k:1}"* ]] || N="${N//${u:k:1}/${l:k:1}}"; done
}
own_plain() { if [ "${#1}" -le $((BASH_VERSINFO[0] < 4 ? 60 : 600)) ]; then own_short "$1"; else N="$(set -o pipefail; printf '%s' "$1" | LC_ALL=C sed 's/\\[nrt]/ /g' | LC_ALL=C tr 'A-Z' 'a-z' | LC_ALL=C tr -s '[:punct:][:space:]' ' ')" || N=no; fi; N=" $N "; while [[ $N == *"  "* ]]; do N="${N//  / }"; done; while [[ $N == "  "* ]]; do N="${N# }"; done; while [[ $N == *"  " ]]; do N="${N% }"; done; }      # N = its words, one space around each: a quote may differ in its commas. What cannot be read is a no
own_sent() { case "$1" in [\\\ \<\[A]*) [[ $1 =~ ^$SENT ]] && return 0 ;; esac; [[ $1 == *"$SENT_END" ]]; }      # own_sent TEXT: sent by Claude Code or another session, not by the user
# Of a tool's result only what the user said with their no (then the row has holdsPersonsWords: any such no counts) or their yes (a text behind the result; the texts inside a result are the tool's)
OWN_SAID='/"tool_use_id"/{
/"holdsPersonsWords":true/{
s/.*/"refused"/
b
}
/},{"type":"text","text":"/!d
s/,"toolUseResult":.*//
/"type":"tool_result","content":"/s/},{"type":"text","text":"/@/
s/]},{"type":"text","text":"/@/
s/"is_error":[a-z]*},{"type":"text","text":"/@/
s/"tool_use_id":"[^"]*"},{"type":"text","text":"/@/
/@/!d
s/^[^@]*@/"allowed","text":"/
}'; OWN_SAID=${OWN_SAID//@/$'\001'}
# Rows that do not count. First the results of tools with nothing said in them: they are most of a long record, and one look for the three marks costs less than each of the later ones
OWN_SKIP='/"tool_use_id"/{
/"(holdsPersonsWords":true|toolUseResult":\{"questions"|type":"text","text":")/!d
}
/"(isSidechain|isMeta|isCompactSummary)":true|"type":"api-request-blob"/d'
own_past() { REST="${1%%"${BASH_REMATCH[0]}"*}"; REST="${1:${#REST}+${#BASH_REMATCH[0]}}"; }      # own_past TEXT, right after a pattern was found in it -> REST = what follows that place. "${1#*...}" says the same, but takes the bash of a Mac half a second when 18 KB were found
own_rows() {  # own_rows FILE [FROM]: the rows of a record that count, from byte FROM on; 1: none, 2: it cannot be read
  # dd moves on to that byte and grep reads from there: "tail -c +FROM" does it sign by sign on a Mac
  local r=2
  { [ "${2:-0}" = 0 ] || dd bs="$2" count=1 of=/dev/null 2>/dev/null || return 2; grep -ah -e '"type":"user"' -e '"role":"assistant".*"type":"text"'; r=$?; } < "$1"
  return "$r"
}
own_talk() {  # own_talk SESSION [FROM: only what stands behind this byte] -> TK_N messages of the user's, TK_LAST the latest, TK_SAID what was replied between the last two; TK_Q and TK_A the questions and answers when it came from the question dialog, TK_ASK what was offered there, TK_PICK what was picked beside a reply of their own, TK_NOTE the notes they added to their answers, and what they said since when they refused or allowed a tool; 1 without a record, 2 when it cannot be read to its end: then what was read so far is no answer
  local f INPUT V said=() last=() a q w o p r n t re='"content"[[:space:]]*:[[:space:]]*"(([^"\\]|\\.)*)"' qa='^,?("([^"\\]|\\.)*"):("([^"\\]|\\.)*"|\[("([^"\\]|\\.)*"(,"([^"\\]|\\.)*")*)?\])' qu='"question":("([^"\\]|\\.)*")' rp=',"response":"(([^"\\]|\\.)*)"' nt='[{,]"notes":"(([^"\\]|\\.)+)"' tx='"text"[[:space:]]*:[[:space:]]*"(([^"\\]|\\.)*)"'
  TK_N=0; TK_LAST=""; TK_SAID=""; TK_Q=(); TK_A=(); TK_ASK=""; TK_PICK=""; TK_NOTE=""
  for f in "$D"/projects/*/"$1".jsonl; do [ -f "$f" ] && break; done
  [ -f "$f" ] || { for f in "$D"/projects "$D"/projects/*/; do [ ! -d "$f" ] || { [ -r "$f" ] && [ -x "$f" ]; } || return 2; done; return 1; }
  # api-request-blob: newer records keep copies of earlier messages in between; an old reply would pass for the latest one
  # LC_ALL=C: a row is cut by bytes, and with a language set sed ends at half a letter and =~ finds nothing in a row that has one.
  # The size of the record stands in front and, when every step went well, at the end: grep's 1 only means that nothing was found
  local IFS=$'\n' rows REST; local -x LC_ALL=C; set -f
  { rows=($(wc -c < "$f"
    own_rows "$f" "${2:-0}" | sed -E "$OWN_SKIP" | sed -e '/"toolUseResult":{"questions"/{s/.*\("toolUseResult":{"questions"\)/\1/;b' -e '}' -e "$OWN_SAID" | tail -n 300 | cut -c1-20000
    [[ ${PIPESTATUS[*]} =~ ^[01](.0)+$ ]] && wc -c < "$f")); } 2>/dev/null      # into an array: from a pipe bash reads one byte at a time
  set +f; IFS=$' \t\n'; n=$((${#rows[@]} - 1))
  [ "$n" -gt 0 ] && [[ ${rows[0]}${rows[n]} != *[!0-9\ ]* ]] && [ "${rows[n]}" -ge "${rows[0]}" ] && [ "${rows[0]}" -ge "${2:-0}" ] || return 2
  unset "rows[0]" "rows[n]"
  for INPUT in "${rows[@]}"; do
    [ "${#INPUT}" -lt 20000 ] || [[ $INPUT != *[$'\200'-$'\377'] ]] || INPUT="${INPUT%[$'\300'-$'\377']*}"; INPUT+='"'      # a long one is cut, and closed again; its last letter goes, it may be half of one
    case "$INPUT" in      # said with a no or a yes to a command, a file change or a plan: no message of its own, and like a note it can only stop
      '"refused"'*) TK_NOTE+=" no"; continue ;;
      '"allowed"'*) a="$INPUT"; while [[ $a =~ $tx ]]; do own_past "$a"; a="$REST"; V="${BASH_REMATCH[1]}"; [[ $V =~ ^\<[a-z]+[-_][a-z_-]*\> ]] || own_sent "$V" || TK_NOTE+=" $V"; done      # not what the app adds ("<system-reminder>...")
        [[ $a == '}]}'* ]] || TK_NOTE+=" no"; continue ;;      # not closed behind the last one: it is cut, and may go on with a no
    esac
    if [[ $INPUT == *'"role":"assistant"'* ]]; then said+=("$INPUT"); continue; fi      # its text is read below, and only what stands before the last message
    q=(); w=(); o=""; p=""; n=""
    if [[ $INPUT == *'"toolUseResult":{"questions"'* ]]; then      # answered in Claude Code's question dialog: only what was picked or typed, not the question
      p="${INPUT##*\"toolUseResult\":\{\"questions\"}"; o="${p%%\"answers\":\{*}"; r=""
      t="$p"; while [[ $t =~ $nt ]]; do n+=" ${BASH_REMATCH[1]}"; own_past "$t"; t="$REST"; done      # a note can only stop it as well, also one where nothing was picked
      a="${p#*\"answers\":\{}"; V=""
      while [[ $a =~ $qa ]]; do V+=" ${BASH_REMATCH[3]}"; q+=("${BASH_REMATCH[1]}"); w+=("${BASH_REMATCH[3]}"); a="${a:${#BASH_REMATCH[0]}}"; done
      # closed with a reply of the user's own: that is the message, like a typed one, and what they had picked can only stop it. It stands behind the answers: a question can be called "response" too. Answers that cannot be read to their end, or a row that is cut, may go on with a no
      [[ $a == "}"* && $a =~ $rp ]] && r=" ${BASH_REMATCH[1]}"; [[ $a == "}"*'}"' ]] || r+=" no"
      if [ -z "$r$n" ]; then said+=("=$p"); else said+=("=$o"); fi; p=""
      a="$o"; while [[ $a =~ $qu ]]; do own_past "$a"; a="$REST"; [[ ${q[*]} == *"${BASH_REMATCH[1]}"* ]] || { q+=("${BASH_REMATCH[1]}"); w+=('""'); }; done      # one left open has no answer there
      V="${V//[\[\]]/ }"; [ -z "$r" ] || { p="$V "; V="$r"; q=(); w=(); }; V="${V:-${n:+ }}"
    elif [[ $INPUT =~ $re ]]; then V="${BASH_REMATCH[1]}"; own_sent "$V" && continue
    else                                                     # in parts: what an editor adds ("<ide_opened_file>...") stands in front of the user's words
      a="$INPUT"; V=""; t=""
      while [[ $a =~ $tx ]]; do
        own_past "$a"; a="$REST"; r="${BASH_REMATCH[1]}"
        case "$r" in "<command-"*) V+="$r" ;; "<"*) ;; *) if own_sent "$r"; then t=1; elif [ -n "$t" ]; then n+=" $r"; else V+="${V:+ }$r"; fi ;; esac      # what follows a part that was sent may belong to it: like a note it can only stop
      done; [ -n "$V" ] || TK_NOTE+="$n"
    fi
    case "$V" in "<command-"*) ;; ""|"<"*|"[Request interrupted"*|"Caveat:"*|"This session is being continued"*) continue ;; esac
    TK_N=$((TK_N + 1)); TK_LAST="$V"; last=("${said[@]}"); said=(); TK_Q=("${q[@]}"); TK_A=("${w[@]}"); TK_ASK="$o"; TK_PICK="$p"; TK_NOTE="$n"
  done
  for INPUT in "${last[@]}"; do case "$INPUT" in "="*) TK_SAID+=" ${INPUT:1}" ;; *) jfield text; TK_SAID+=" $V" ;; esac; done
  return 0
}
own_kw() {  # own_kw LINE FILE -> KW = the telling words of the line and its topic
  local FT; fact_text "$1"; told_words "$FT ${2//-/ }"; [ "${#KW[@]}" -gt 0 ] || KW=("${2//-/ }")
}
own_uses() {  # own_uses TEXT N, after own_kw: does TEXT (from own_plain) use N of those words (all there are, when fewer)? USED = how many, 9 for all
  local k n=0
  shopt -s nocasematch
  for k in "${KW[@]}"; do [[ $1 == *" $k"* ]] && n=$((n + 1)); done
  shopt -u nocasematch
  [ "$n" = "${#KW[@]}" ] && n=9; USED="$n"; [ "$n" -ge "$2" ]
}
own_names() { local KW=() N; own_kw "$2" "$3"; own_plain "$1"; own_uses "$N" "${4:-1}"; }      # own_names TEXT LINE FILE [N]
own_request() {  # own_request LINE FILE [undo [ID]]: does the user's latest message itself ask for LINE to be changed, removed or taken back?
  local m="${TK_LAST:0:2000}" bare=1 r=1 l id="" last=""
  [ -z "$TK_NOTE" ] || return 1      # with a note beside it, it is judged as an answer
  local verb='(remove|delete|drop|correct|update|change|replace|reword|fix|forget|undo|revert)' no='(not|never|cannot|without|if|unless|whether|why|how|what|explain|nobody|stop|avoid|(do|does|did|wo|would|should|could|ca|is|was)n[^a-z ]{0,3}t)'
  local ask='^[[:space:]]*((and|but|so|hey|wait)[,[:space:]]+)?(why|when|who|how|what|which|where|did|do|does|have|has|had|was|were|is|are|should|shall)[[:space:]]'
  shopt -s nocasematch
  if [[ $m =~ (^|[^a-z])$no[,[:space:]]([^.\;!?]*[[:space:]])?$verb || $m =~ $ask ]]; then :      # "don't ever delete ...", "why did you delete ...?"
  elif [[ $m == *'?'* && ! $m =~ (can|could|would|will)[[:space:]]+(you|we)[[:space:]]+((please|also|just)[[:space:]]+)*$verb[[:space:]] && ! $m =~ ^[[:space:]]*((please|ok|okay)[,[:space:]]+)*$verb[[:space:]] ]]; then :
  elif [[ $m =~ ^[[:space:]]*((please|pls|ok|okay|no|actually)[,[:space:]]+)*(undo|revert|forget|take)([[:space:]]+(that|it|this|the[[:space:]]last[[:space:]](one|change|thing|note)))?([[:space:]]+back)?[[:space:].!]*$ ]]; then bare=0
  elif [ -n "${4:-}" ] && [[ $m =~ (^|[^a-z])(undo|revert)[[:space:]]+([a-z]+[[:space:]]+){0,3}"$4"([^0-9]|$) ]]; then r=0
  elif [[ $m =~ ^[[:space:]]*(Remove[[:space:]]this[[:space:]]note[[:space:]]from|Change[[:space:]]this[[:space:]]note[[:space:]]in)[[:space:]] \
     || $m =~ (^|[^a-z])(remove|delete|drop|correct|update|change|replace|reword|fix)[[:space:]]+(the|that|this|my|your)[[:space:]]+([^[:space:]]+[[:space:]]+){0,3}note([^a-z]|$) \
     || $m =~ (^|[^a-z])forget[[:space:]]+(that|this|it|about|the|what|my)([^a-z]|$) ]]; then r=2; fi
  shopt -u nocasematch
  [ "$r" = 2 ] && { own_names "$m" "$1" "$2"; return; }
  [ "$bare" = 0 ] || return "$r"
  [ "${3:-}" = undo ] && [ -z "${4:-}" ] && return 0
  [ -f "$HIST" ] && while IFS= read -r l || [ -n "$l" ]; do l="${l%$'\r'}"      # every line of the latest save
    if [[ $l == @* ]]; then [ "${l%% *}" = "$id" ] || last=""; id="${l%% *}"; elif [[ $l == +* ]]; then last+=$'\n'"${l#+}"$'\n'; fi; done < "$HIST"
  [[ $last == *$'\n'"$1"$'\n'* ]] && return 0
  WHY="For \"undo that\" run the undo command. If they mean this line, they have to say so."; return 1
}
own_tie() {  # own_tie LINE FILE: of a dialog with several questions, TIE = the answer to the one that names the line best (nothing, when two do and were answered differently; all, when none does), and TIE_NO = those where a no counts.
  # A no is left out there only when one question quotes the whole line, of three words or more, and the no was picked for one that quotes another saved note and has nothing else that may mean the line. All others count, as in a message
  local i k t q x N FT KW=() p=() o=() no="" at=0 tie="" best=2 USED more='them|they|these|those|both|either|neither|all|any|every|everything|anything|nothing|none|rest|other|others|first|second|third|last|previous|above|notes|lines|changes'
  TIE="$TK_LAST"; TIE_NO="$TK_PICK$TK_LAST$TK_NOTE"; [ "${#TK_Q[@]}" -gt 1 ] || return 0
  own_kw "$1" "$2"; fact_text "$1"; t="${FT//$'\36'/ }"; for i in "${!TK_Q[@]}"; do t+=$'\36'"${TK_Q[i]}"$'\36'"${TK_A[i]}"; done
  t+="$(LC_ALL=C sed -n -E 's/^- (.*'"${INK/$'\n'/}"')[[:space:]]*\(20[0-9][0-9]-[0-9][0-9], (told by user|found by Claude)[^)]*\)[[:space:]]*$/'$'\36'' \1/p' "$RULES"/*.md "$COLD"/*.md 2>/dev/null)"      # and the saved notes; sed takes no line feed in a set
  own_plain "$t"; IFS=$'\36' read -r -d '' -a p <<< "$N"; o=("${p[@]:2*${#TK_Q[@]}+1}")      # all at once: each own_plain starts four programs
  t="${p[0]% } "; [[ $t == " "*" "*" "*" " ]] && for i in "${!TK_Q[@]}"; do [[ ${p[2*i+1]} == *"$t"* ]] && at=1; done
  for i in "${!TK_Q[@]}"; do
    q="${p[2*i+1]}"; N="${p[2*i+2]%$'\n'}"; x=""
    if [ "$at" = 1 ] && [[ $q == *"$t"* ]]; then USED=10; else own_uses "$q $N" 1; fi
    if [ "$USED" -ge "$best" ]; then if [ -z "$tie" ] || [ "$USED" -gt "$best" ]; then tie=" ${TK_A[i]}"; elif [ "$tie" != " ${TK_A[i]}" ]; then tie=" "; fi; best="$USED"; fi
    [ "$USED" = 10 ] || for k in "${o[@]}"; do k="${k%$'\n'}"; [[ $k == " "*" "*" "*" " && $q == *"$k"* ]] && { q="${q/"$k"/ }"; x=1; }; done
    if [ -z "$x" ] || [[ $q =~ \ (it|its|that|this|same|one|ones|sure|really|$more)\  || $N =~ \ ($more)\  || $TK_ASK != *"\"label\":${TK_A[i]}"* ]] || own_uses "$q $N" 1; then no+=" ${TK_A[i]}"; fi
  done
  [ -z "$tie" ] || TIE="${tie//[\[\]]/ }"; [ "$at" = 0 ] || [ -n "$TK_NOTE" ] || TIE_NO="${no//[\[\]]/ }"
}
own_back() {  # own_back LINE FILE BARE: does the user's latest message itself ask for LINE, which was taken out, to come back? BARE=1: it is in the latest change, so "bring it back" is enough
  local N
  [ -z "$TK_NOTE" ] || return 1
  own_plain "${TK_LAST:0:2000}"
  [[ $N =~ $BACK_NO ]] && return 1
  [ "$3" = 1 ] && [[ $N =~ $BACK_BARE ]] && return 0
  [[ $N =~ $BACK_SAID ]] && own_names "$N" "$1" "$2"
}
own_asked() {  # own_asked ANSWER SESSION LINE FILE [undo|back ID [BARE]] -> true when the user has agreed to a change of LINE; otherwise WHY says what is missing
  local said N last no all TIE TIE_NO w aye='(yes|yep|yeah|yup|ok|okay|sure|ja|oui|si|agreed|go ahead|do it|do that|please (do|change|replace|remove|delete|update))' sid="${CLAUDE_CODE_SESSION_ID:-$2}" ask='End your reply with a Proposed: line that gives the old text and the new one, say what speaks for it, and wait. After their yes run the command again with --answer "<their words>".'
  own_plain "$1"; said="$N"; WHY="They have not been asked. $ask"
  [ -n "$OWN_APP" ] && { [ -n "${said// /}" ]; return; }
  clean_id "$sid"; sid="$ID"
  [ -n "$sid" ] || { WHY="Run it again with --session and the id of this session."; return 1; }
  own_talk "$sid"; w=$?
  [ "$w" != 2 ] && [[ $TK_LAST$TK_PICK$TK_NOTE =~ ^.*$ ]] || { WHY="$OWN_UNREAD"; return 1; }      # nor with bytes that are no letters: =~ would not see a no there
  if [ "$w" = 1 ]; then
    [ -e "$SI/fails/$sid.at" ] || { WHY="No session with the id $sid is known here. Run it again with --session and the id of this session."; return 1; }
    [ -n "${said// /}" ]; return
  fi
  if [ "${5:-}" = back ]; then      # a line that was taken out: it comes back when they ask for that, or say yes to a reply that offered it. A yes to the removal is none
    own_back "$3" "$4" "${7:-}" && return 0
    [ -n "${6:-}" ] && { own_plain "$TK_LAST"; [ -z "$TK_NOTE" ] && [[ $N =~ ^\ ((please|ok|okay|yes|no)\ )*(undo|revert)\ ([a-z]+\ ){0,3}$6\  ]] && return 0; }
    own_plain "$TK_SAID"; [[ $N =~ $BACK_OFFER ]] || return 1
  else own_request "$3" "$4" "${5:-}" "${6:-}" && return 0; fi
  [ -n "${said// /}" ] && [ "$TK_N" -gt 1 ] || return 1
  own_tie "$3" "$4"; own_plain "$TIE"; last="$N"; [ "$TIE" = "$TIE_NO" ] || own_plain "$TIE_NO"; no="$N"; all="$N"
  # an emoji or accent may arrive garbled in a Windows terminal: then the rest has to match
  [[ $last == *"$said"* ]] || { w="$(printf '%s' "$said" | LC_ALL=C tr '\200-\377' ' ')"; [ -n "${w// /}" ] && { own_plain "$w"; w="$N"; own_plain "$(printf '%s' "$last" | LC_ALL=C tr '\200-\377' ' ')"; [[ $N == *"$w"* ]] && said="$last"; }; }
  [[ $last == *"$said"* ]] || { WHY="--answer has to be words from their latest message. If that message was no answer to this, they have not been asked. $ask"; return 1; }
  for w in problem worries objection objections; do no="${no#" no $w"}"; done
  [[ $no == *" why not "* ]] && no="${no%%" why not "*} ${no#*" why not "}"
  if [[ $no =~ \ (no|nope|nah|not|don\ t|dont|do\ not|never|stop|wait|keep|leave|stay|stays|unchanged|cancel|skip|except|but|nein|nicht|kein|keine|lass|bleibt|non|pas)\  ]]; then
    WHY="Their latest message says no to something, and it cannot be told to what. Ask about this line alone, and wait."
    [[ $no =~ ^\ (yes|yep|yeah|yup|ok|okay|sure|ja|oui|si|agreed|go\ ahead)\  && ! $no =~ ^\ [a-z]+\ (no|nope|nah|not|don\ t|dont|do\ not|never|stop|wait|keep|leave|cancel|skip|nein|nicht)\  ]] || return 1
    [[ $no =~ \ (no|not|don\ t|dont|do\ not|never|keep|leave|except|but|skip)\ ([a-z]+\ )?((it|that|this|them|these|those)\ |$) ]] && return 1      # no to "it" or "that": to what?
    own_names "$all" "$3" "$4" && return 1
    [ "$said" = "$all" ] || { [ "$last" = "$all" ] && WHY="Their latest message also says no to something. Read it again: only if it agrees to this very change, run the command again with the whole message as --answer."; return 1; }
  fi
  if [[ $TIE$TK_NOTE == *'?'* && ! $last =~ ^\ $aye\  ]]; then      # a question is no yes, unless one stands beside it
    own_plain "${TIE##*'?'}"
    [[ $TK_NOTE != *'?'* && $N =~ ^\ $aye\  ]] || { WHY="Their latest message is a question, not an answer. Answer it, ask about this line again, and wait."; return 1; }
  fi
  own_names "$TK_SAID" "$3" "$4" 2 && return 0
  # or they name it themselves, and say what is to happen: "yes, and change my GATEWAY_URL line too"
  [ "${5:-}" != back ] || { WHY="Your reply before their latest message did not name this line, so that message was no answer about it. $ask"; return 1; }
  [[ $TIE != *'?'* && $last =~ \ (yes|yep|ok|okay|sure|ja|oui|si|change|replace|correct|update|remove|delete|drop|fix|forget)\  ]] && own_names "$last" "$3" "$4" 2 && return 0
  WHY="Your reply before their latest message did not name this line, so that message was no answer about it. $ask"
  return 1
}

# ---------- a new note in ask mode ----------
# --ok alone proves nothing: in experiment 251 four sessions gave it unasked. So a new fact is written only when
#   - it was proposed before the user's latest message, by the command or in the reply before that message, or
#   - the prompt hook marked the latest message as a yes ("remember that ..."), or that message opens with a yes to a proposal
#     and tells one more fact; in both cases only what the message itself says, and of a marked one its first sentence.
# Whether the user did agree to what was proposed is still for Claude to read. fails/<session>.asks holds "=" for each message
# of the user's and "yes" for a marked one, both from the prompt hook, and "+<fact>" for each proposal of the command.
ok_same() {  # ok_same FACT TEXT (from own_plain): does TEXT say this fact? It holds two of its telling words and at least a third of them (a session rewords and adds); of a fact with fewer, half of all its words
  local k KW=() N n=0 min=2
  told_words "$1"
  if [ "${#KW[@]}" -lt 2 ]; then own_plain "$1"; read -r -a KW <<< "$N"; min=$(( (${#KW[@]} + 1) / 2 )); fi
  for k in "${KW[@]}"; do [[ $2 == *" $k"* ]] && n=$((n + 1)); done
  [ "$n" -ge "$min" ] && [ $((n * 3)) -ge "${#KW[@]}" ]
}
ok_proposed() { [ -z "$2" ] || { mkdir -p "$SI/fails" && printf '+%s\n' "$1" >> "$SI/fails/$2.asks"; } 2>/dev/null; }      # ok_proposed FACT SESSION
ok_read() {  # ok_read SESSION, once for ok_given: OK_OLD what was proposed before the latest message, OK_JUST=1 when some of it right before, OK_YES=1 for a marked message, OK_N messages; OK_TALK=1 when Claude Code's record can be read (TK_*, own_talk), 2 when there is one that cannot, or what the prompt hook writes cannot be read or written
  local line new=() N
  OK_OLD=(); OK_JUST=0; OK_YES=0; OK_N=0; OK_TALK=0; OK_SAID=""; OK_MSG=""
  [ -f "$SI/fails/$1.asks" ] && while IFS= read -r line; do line="${line%$'\r'}"
    case "$line" in =) OK_N=$((OK_N + 1)); OK_YES=0; OK_JUST=0; [ "${#new[@]}" = 0 ] || { OK_JUST=1; OK_OLD+=("${new[@]}"); new=(); } ;; yes) OK_YES=1 ;; +*) new+=("${line#+}") ;; esac
  done < "$SI/fails/$1.asks"
  own_talk "$1" || { [ "$?" = 1 ] && { [ ! -e "$SI/fails/$1.asks" ] || [ -r "$SI/fails/$1.asks" -a -w "$SI/fails/$1.asks" ]; } || OK_TALK=2; return 0; }
  OK_TALK=1; line="$TK_LAST"
  [ "$OK_YES" = 0 ] || { line="${line%%[.\!?;][[:space:]\\]*}"; line="${line%%[Bb]y the way*}"; line="${line%%[Bb]tw*}"; }
  own_plain "$line"; OK_MSG="$N"
  own_plain "${TK_SAID%%self-improve is installed.*}"; OK_SAID="$N"      # the welcome speaks of saving, and proposes nothing
}
ok_given() {  # ok_given FACT SESSION, after ok_read: may this new fact be written? Otherwise WHY says what is missing
  local p N aye='^ (yes|yep|yeah|yup|ok|okay|sure|ja|oui|si|agreed|go ahead|do it|do that|please do) ' ask=' (propos[a-z]*|save|saving|remember) '
  WHY="The user has not agreed to this yet: end your reply with the Proposed line, wait, and run this again with --ok after their yes."
  [ -z "$OWN_APP" ] || return 0
  [ -n "$2" ] || { WHY="Run it again with --session and the id of this session."; return 1; }
  for p in "${OK_OLD[@]}"; do own_plain "$p"; ok_same "$1" "$N" && return 0; done
  [ "$OK_TALK" != 2 ] || { WHY="$OWN_UNREAD"; return 1; }
  if [ "$OK_TALK" = 0 ]; then
    [ "$OK_YES" = 0 ] || return 0
    [ "$OK_N" = 0 ] || return 1
    [ -e "$SI/fails/$2.at" ] && return 0      # an app without a prompt hook: nothing can be known there
    WHY="No session with the id $2 is known here. Run it again with --session and the id of this session."; return 1
  fi
  [[ $OK_SAID =~ $ask ]] && { OK_JUST=1; ok_same "$1" "$OK_SAID" && return 0; }
  [ "$OK_YES" = 1 ] || { [ "$OK_JUST" = 1 ] && [[ $OK_MSG =~ $aye && $TK_LAST != *'?'* ]]; } || return 1
  ok_same "$1" "$OK_MSG"
}

ok_skill() {  # ok_skill NAME SESSION FROM: has the user said yes to this new skill since it was shown, when the record was FROM bytes long? Otherwise WHY says what is missing
  local p N all OK_OLD OK_JUST OK_YES OK_N OK_TALK OK_SAID OK_MSG said
  WHY="The user has not said yes to it yet. Show its text, ask, and wait; run this again with --ok after a clear yes."
  own_talk "$2" "$3"
  case $? in
    2) WHY="$OWN_UNREAD"; return 1 ;;
    1) ok_read "$2"; [ "$OK_TALK" != 2 ] || { WHY="$OWN_UNREAD"; return 1; }      # no record: only that there was a message since can be known
       for p in "${OK_OLD[@]}"; do [ "$p" = "new skill $1" ] && return 0; done
       [ "$OK_N" = 0 ] || return 1
       WHY="No session with the id $2 is known here. Run it again with --session and the id of this session."; [ -e "$SI/fails/$2.at" ]; return ;;      # an app without a prompt hook: nothing can be known there
  esac
  [ "$TK_N" -gt 0 ] || return 1
  [[ $TK_LAST$TK_PICK$TK_NOTE =~ ^.*$ ]] || { WHY="$OWN_UNREAD"; return 1; }
  if [ "$TK_N" -gt 1 ]; then own_plain "$TK_SAID"; said="$N"; own_plain "$1"; [[ $said == *"$N"* ]] || return 1; fi      # other messages in between: then the reply before this one has to name the skill again
  own_plain "$1"; said="$N"; own_plain "$TK_LAST $TK_PICK $TK_NOTE"; all="${N//"$said"/ the skill }"; own_plain "$TK_LAST"; N="${N//"$said"/ the skill }"
  while [[ $all =~ $SKILL_MILD ]]; do all="${all/"${BASH_REMATCH[0]}"/yes }"; done
  while [[ $N =~ $SKILL_MILD ]]; do N="${N/"${BASH_REMATCH[0]}"/yes }"; done
  [[ $N =~ $SKILL_YES && ! $all =~ $SKILL_NO ]] || return 1
  [[ $TK_LAST$TK_PICK$TK_NOTE != *'?'* || $N =~ ^\ (yes|yep|yeah|yup|ja|oui)\  ]]
}

# ---------- PreToolUse, after the secret guard: the same for a file edited by hand ----------
own_json() { local v="$1"; [[ $v == *'\'* ]] && jsub '\' '\\'; [[ $v == *'"'* ]] && jsub '"' '\"'; [[ $v == *$'\t'* ]] && jsub $'\t' '\t'; N="$v"; }      # N = the text as it stands in the hook's JSON
own_straight() { local v="$1"; jsub $'\xe2\x80\x98' "'"; jsub $'\xe2\x80\x99' "'"; jsub $'\xe2\x80\x9c' "$2"; jsub $'\xe2\x80\x9d' "$2"; N="$v"; }      # own_straight TEXT DOUBLE -> N = TEXT with straight quotes, DOUBLE for a double one
own_ends() {  # own_ends B: behind the month in REST stands B, and then the line is over
  local m="${rest:7:${#1}}" k=$((7 + ${#1}))
  [ "$m" = "$1" ] || return 1
  m="${rest:$k:200}"; m="${m%%[![:space:]]*}"; k=$((k + ${#m}))
  [ "$k" -ge "${#rest}" ] || [[ ${rest:$k:2} == \\[nr] ]]
}
own_has() {  # own_has TEXT LINE: does TEXT, as it stands in JSON, still have LINE, as a line of its own and marked as it was? The month may differ
  local rest="\\n$1" re='^(.*)20[0-9][0-9]-[0-9][0-9](, told by user.*'"$INK"')[[:space:]]*$' N FT a b
  [[ $2 =~ $re ]] || return 1
  a="${BASH_REMATCH[1]}"; b="${BASH_REMATCH[2]}"; own_json "$a"; a="\\n$N"; own_json "$b"; b="$N"
  while [[ $rest == *"$a"* ]]; do
    rest="${rest#*"$a"}"
    [[ $rest == 20[0-9][0-9]-[0-9][0-9]* ]] || continue
    own_ends "$b" && return 0
    # marking it as given to the team is no loss once it was given: the text stands on a branch of the team's folder
    [ -n "$OWN_TEAM" ] && own_ends "${b%)}, shared with the team)" && { fact_text "$2"; [ -n "$(git -C "$OWN_TEAM" log --branches -1 --format=%h -S"$FT" 2>/dev/null)" ]; } && return 0
  done
  return 1
}
own_put() {  # own_put NAME VALUE: $NAME and ${NAME} in c become VALUE
  local s o
  for s in "\$$1" "\${$1}"; do o=""; while [[ $c == *"$s"* ]]; do o+="${c%%"$s"*}$2"; c="${c#*"$s"}"; done; c="$o$c"; done
}
own_a1() { N="$1"; case $OSTYPE in msys*|cygwin*) N="${N//$'\xa0'/$'\xa1'}" ;; esac; }      # N = a text that is only judged, without the byte A0: many letters end in it, and with no language set =~ in Git Bash takes it for a blank. The next letter does as well
own_bare() {  # own_bare COMMAND TOOL, the command as it stands in JSON -> N = the command as bash gets it, line ends as ";", where the note commands it begins with have lost their
  # options and their quoted here-document: bash takes those as plain text, so nothing in them is a command. In doubt a part stays, and is looked at; PowerShell quotes in another way, there all of it does
  local v m end body out="" parts=() p nl=$'\n' var='\$[A-Za-z_]+|\$\{[A-Za-z_]+\}' in w pre note doc
  # no ${v//}: bash 3.2 needs 26 s for it at 40 KB. %b leaves the backslash in front of a quote, and in JSON every quote has one
  printf -v v '%b' "$1"; own_a1 "$v"; v="$N"; IFS='"' read -r -d '' -a parts <<< "$v"; printf -v v '%s"' "${parts[@]%\\}"; v="${v%?}"
  p="[^]["$' \t\n\v\f\r'"!\"#\$&'()*;<>?\\^\`{|}]"      # a letter that means itself to bash without quotes: the plain ones, _ . / ~ : @ % + = , - and all beyond ASCII, as in /srv/café. The blanks one by one: in Git Bash with no language set [:space:] and [:cntrl:] take in bytes of other letters
  in="([^\"\\\`\$]|\\\\.|$var)*"; w="($p|\"$in\"|'[^']*'|$var)+"
  pre="^[[:space:]]*((cd[[:blank:]]+$w|[A-Za-z_][A-Za-z0-9_]*=($w)?)[[:blank:]]*(&&|;|$nl)[[:space:]]*)*"
  note="^bash[[:blank:]]+(\"${in}si\\.sh\"|'[^']*si\\.sh'|($p|$var)*si\\.sh)[[:blank:]]+note([[:blank:]]+$w)*"
  doc="^[[:blank:]]*<<[[:blank:]]*(\"[A-Za-z_]+\"|'[A-Za-z_]+')(([[:blank:];&|>][A-Za-z0-9_./~:;&|>=, -]*)?)$nl"
  while [ "$2" = Bash ] && [[ ${v:0:4000} =~ $pre ]] && m="${BASH_REMATCH[0]}" && out+="$m" && v="${v:${#m}}" && [[ ${v:0:4000} =~ $note ]]; do
    out+="bash si.sh note"; v="${v:${#BASH_REMATCH[0]}}"
    if [[ ${v:0:4000} =~ $doc ]]; then                     # what stands behind it on the same line is a command, the text begins below
      m="${BASH_REMATCH[2]}"; end="$nl${BASH_REMATCH[1]:1:${#BASH_REMATCH[1]}-2}$nl"; body="$nl${v:${#BASH_REMATCH[0]}}$nl"
      [[ $body == *"$end"* ]] || break
      v="${body%%"$end"*}"; v="${body:${#v}+${#end}}"; out+="$m$nl"
    elif [[ ${v:0:9} =~ ^[[:blank:]]*(\;|\&\&|\|\||$nl) ]]; then out+="${BASH_REMATCH[0]}"; v="${v:${#BASH_REMATCH[0]}}"
    else break; fi
  done
  IFS="$nl" read -r -d '' -a parts <<< "$out$v"; printf -v N '%s;' "${parts[@]}"
}
own_real() { cd -P "$1" 2>/dev/null && R="$PWD"; }      # R = the real path of a folder. It goes there, for a $( ) takes 10 ms in Git Bash: only in a subshell, and with whole paths
own_place() {  # own_place PATH -> Q = the path from the folder D on; true only when its real place is in the session's folder (ROOT) or the one for temporary files, and there not in a folder with a dot, as .git, nor in Claude's own (REAL) or a Library of a Mac, from where programs start. A worktree of Claude Code is no such folder
  local r p x='(^|/)([.][^/]|CLAUDE[.]local[.]md$)|[.]asks$' w='/.claude/worktrees/'
  case "$1" in "~/"*) Q="$HOME/${1:2}" ;; "~"*|*"~"[0-9]*) return 1 ;; /*) Q="$1" ;; *) Q="$D/$1" ;; esac      # ~NAME is a variable in zsh, GIT~1 is .git on Windows
  case "$1" in [A-Za-z]:/*) case $OSTYPE in msys*|cygwin*) Q="$1" ;; *) return 1 ;; esac ;; esac
  [ "${#Q}" -lt 900 ] || return 1                         # of a path that is too long the disk says that nothing is there
  r="$Q"; while [ ! -d "$r" ] && [[ $r == */* ]]; do [ ! -L "$r" ] || return 1; r="${r%/*}"; done
  own_real "${r:-/}" && r="$R" && [[ $r/ == "$ROOT"/* || $r/ == "$TEMP"/* ]] || return 1
  p="${r/$w//}"; shopt -s nocasematch; [[ ${1/$w//} =~ $x || $p =~ $x || ( $r/ == */Library/* && $r/ != */Library/Application\ Support/Claude/scratch-workspaces/* ) ]] && r=""; for p in "${REAL[@]}"; do [[ $r/ == "$p"/* ]] && r=""; done; shopt -u nocasematch; [ -n "$r" ]
}
own_writes() {  # own_writes COMMAND, as it stands in JSON: does it do nothing but write texts into new files of the project, cat > notes/x.py <<'EOF'? Before that one cd and mkdir -p, plain paths without "..". Bash takes such a text as it is
  # and runs nothing in it, and no new file there is run by the computer by itself. Anything else is refused as before. In a subshell
  local v m k c end n=0 D Q R ROOT TEMP REAL=() nl=$'\n' f='(([A-Za-z]:/)?[A-Za-z0-9_./~+-]+|\\"([A-Za-z]:/)?[A-Za-z0-9_./ +-]+\\")' b=$'[ \t]' s=$'^[ \t\n]+'
  [[ $1 != *'\u00'* ]] || return 1      # a line end written that way is not seen as one by the bash of a Mac
  jfield cwd; [ -z "${CLAUDE_CONFIG_DIR:-}" ] && [ -n "$V" ] && own_real "${V//\\\\//}" && D="$R" || return 1
  ROOT="$D"; own_real /tmp; TEMP="${R:-/tmp}"; own_real "$HOME" && [[ $D != / && $R/ != "$D"/* && $D/ != /System/* ]] || return 1      # not the home folder itself, nor one around it
  for m in "$SI/.." "$SI" "$RULES" "$SI"/../* "$SI"/* "$RULES"/* "$D/.claude"; do case "$m" in "$SI/.."|"$SI"|"$RULES") ;; *) [ -L "$m" ] || continue ;; esac; own_real "$m" && REAL+=("$R"); done
  [ -n "${REAL:-}" ] && own_place . || return 1
  printf -v v '%b' "$1"; v+="$nl"                         # it leaves the backslash in front of a quote, and in JSON every quote has one
  while [[ $v =~ $s ]] && v="${v:${#BASH_REMATCH[0]}}"; [ -n "$v" ]; do
    n=$((n + 1)); [ "$n" -le 20 ] || return 1
    if [[ $n = 1 && ${v:0:2000} =~ ^cd$b+$f$b*\&\& ]]; then c=cd; m="${BASH_REMATCH[1]}"
    elif [[ ${v:0:2000} =~ ^mkdir$b+-p$b+$f$b*(\&\&|\;|$nl) ]]; then c=mkdir; m="${BASH_REMATCH[1]}"
    elif [[ ${v:0:2000} =~ ^cat$b*\>\>?$b*$f$b*\<\<$b*\'([A-Za-z_]+)\'$b*$nl ]]; then c=cat; m="${BASH_REMATCH[1]}"; end="$nl${BASH_REMATCH[${#BASH_REMATCH[@]}-1]}$nl"
    else return 1; fi
    k="${#BASH_REMATCH[0]}"; [[ $m != -* && $m != '\"'[~-]* ]] && own_place "${m//\\\"/}" || return 1; v="${v:k}"
    case "$c" in
      cd) [[ $m == [/~]* || $m == '\"/'* || $m =~ ^(\\\")?[A-Za-z]:/ ]] && own_real "$Q" && D="$R" || return 1 ;;      # a short name may lead elsewhere (CDPATH)
      cat) [ ! -e "$Q" ] && [ ! -L "$Q" ] || return 1
        v="$nl$v"; [[ $v == *"$end"* ]] || return 1; m="${v%%"$end"*}"; v="${v:${#m}+${#end}}" ;;
    esac
  done
  [ "${c:-}" = cat ]
}
own_vars() {  # names set in the same command c: F=...; rm "$F", for f in ...; do
  local i w b q="[\"']?"
  for (( i = 0; i < 8; i++ )); do
    if [[ $c =~ (^|[[:space:]\;\&\|\(])([A-Za-z_][A-Za-z0-9_]*)=$q([^[:space:]\;\&\|\"\']+) ]]; then w="${BASH_REMATCH[2]}"; b="${BASH_REMATCH[3]}"; c="${c/$w=/$w }"
    elif [[ $c =~ (^|[[:space:]\;])for[[:space:]]+([A-Za-z_][A-Za-z0-9_]*)[[:space:]]+in[[:space:]]+([^\;]+)\; ]]; then w="${BASH_REMATCH[2]}"; b="${BASH_REMATCH[3]}"; c="${c/for/each}"
    else break; fi
    own_put "$w" "$b"
  done
}
own_record() {  # own_record COMMAND (from own_bare): would it write to, move or remove a file named like the record of the session sid, in Claude Code's folder of records? Without a record an answer is taken as given. Reading and copying away are no matter. The usual ways only
  local c="$1" r=1 k t re b="(^|[^A-Za-z0-9_-])" d="\\.claude[\"']?[/\\\\]+[\"']?projects" s="[[:space:]]" x="[^;&|]*" q="[\"']" cp e w z="[\\\\\"')]*"
  own_vars; own_put CLAUDE_CODE_SESSION_ID "$sid"; own_put env:CLAUDE_CODE_SESSION_ID "$sid"
  shopt -s nocasematch
  k="$sid$q?\\.jsonl"; w="([^;&|#]|[^[:space:];&|]#)*"; cp="$b(cp|mv|rsync|install|ln|Copy-Item|Move-Item)$s$w"; e="$z$s*(\$|[[:space:];&|)<>\`])"
  t="(\"([^\"[:space:]][^\"]*)?|'([^'[:space:]][^']*)?|([^[:space:]\"';&|<>]|\"[^\"[:space:]][^\"]*\"|'[^'[:space:]][^']*')*)$d[^[:space:];&|<>]*$k"      # its path as a word, with quotes round all or a part of it; a quote with a blank behind it ends a text: grep '>' "..."
  re="$b(cd|pushd|Set-Location)$s$x$d"; [[ $c =~ $re ]] && t="($t|$q?([.][/\\\\]+)?$k)"
  [[ $c =~ $k ]] && for re in "(^|[^=-])>\\|?$s*$t$e" "$b(tee|Tee-Object|Add-Content|Set-Content|Out-File|truncate)$s([^;&|(<]*$s)?$t$e" "$b(sed|perl)$s($x$s)?(-[a-z0-9]*i|--in-place)$x$s$t$e" \
    "$cp$s$t$q?$s*(\$|[;&|)#]|[12]?>)" "$cp$k$q?$s+$w$d[\"'/\\\\A-Za-z0-9_-]*([/\\\\][.])?$q?$s*(\$|[;&|)#]|[12]?>)" "$b(rm|ri|unlink|del|erase|mv|mi|move|Remove-Item|Move-Item|Rename-Item)$s($w$s)?$t$e" "open\\([^;]*$t$z$s*,$s*(mode=)?[\\\\]?$q[rbt]*[wax+]" "((write|append)(File|All)[A-Za-z]*|(remove|delete|unlink|rename|move)(Sync)?)\\($s*$t[\\\\]?[\"'\`]" "$t$z\\.(write_|open\\([\\\\]?$q[rbt]*[wax+])"; do
    [[ $c =~ $re ]] && { r=0; break; }
  done
  shopt -u nocasematch; return $r
}
own_shell() {  # own_shell COMMAND (from own_bare) NAME FOLDER: would this command write over, move or remove the notes file NAME in FOLDER? The usual ways only
  local c="$1" n="$2" d="$3" i w b p ws=() q="[\"']?" e
  e="($|[[:space:];&|)])"
  own_vars
  shopt -s nocasematch                                    # only from here on, as the caller knows: a variable's name has its capitals
  [[ $c == *"$n"* && $c =~ (write_text|writeFile|writelines|WriteAll|\.write\(|os\.(remove|rename|replace)|shutil\.(move|rmtree)|(unlink|rename|rm)(Sync)?\(|[\"\']w[b+]?[\"\']) ]] && return 0
  IFS="\"'" read -r -d '' -a ws <<< "$c"; printf -v c '%s' "${ws[@]}"      # quotes out, "\", "//" and "/./" to "/"; split and joined, as ${c//} and a loop take minutes on a long command
  IFS='\/' read -r -d '' -a ws <<< "$c"; for i in "${!ws[@]}"; do case "${ws[i]}" in ""|.) unset "ws[i]" ;; esac; done; printf -v c '%s/' "${ws[@]}"; c="${c%/}"
  if [ -n "$d" ] && [[ $c == *"$d"* ]]; then              # a wildcard that takes in the file counts as its name
    IFS=$' \t\r' read -r -a ws <<< "$c"
    for w in "${ws[@]}"; do
      [[ $w == *[*?[]* ]] || continue
      b="${w%%[;&|)]*}"; b="${b##*/}"; b="${b//[\"\']/}"
      [ -n "$b" ] && [[ $n == $b ]] && c="${c%%"$w"*}${w%"${w##*/}"}$n ${c#*"$w"}"
    done
    [[ $c =~ (^|[^A-Za-z0-9_-])(rm|unlink|Remove-Item)[[:space:]][^\;\&\|]*"$d"/?$q$e || $c =~ (^|[^A-Za-z0-9_-])(mv|Move-Item)[[:space:]][^\;\&\|]*"$d"/?$q[[:space:]]+[^[:space:]\;\&\|] \
       || $c =~ find[[:space:]][^\;\&\|]*"$d".*(-delete|-exec[[:space:]]+(rm|mv|sed|perl)) || $c =~ (^|[^A-Za-z0-9_-])(cp|mv|rsync|install|ln)[[:space:]][^\;\&\|]*"$n"$q[[:space:]]+[^\;\&\|]*"$d"/?$q$e ]] && return 0
  fi
  [[ $c == *"$n"* ]] || return 1
  # the file itself, not one of the same name elsewhere: a path with its folder in it, or one that does not begin at / or ~
  p="([^[:space:];&|<>]*${d//./\\.}/([^[:space:];&|<>]*/)?|([^/~[:space:];&|<>][^[:space:];&|<>]*/)?)${n//./\\.}"; [ -n "$d" ] || p="[^[:space:];&|<>]*${n//./\\.}"
  [[ $c =~ (^|[^A-Za-z0-9_-])(rm|mv|truncate|unlink|Remove-Item|Move-Item|Clear-Content|Set-Content|Out-File)[[:space:]]([^\;\&\|]*[[:space:]])?$p || $c =~ (sed|perl)([[:space:]].*)?[[:space:]](-[a-zA-Z0-9]*i|--in-place).*[[:space:]]$p \
     || $c =~ (^|[^>])\>\|?[[:space:]]*$p || ( -n "$d" && $c =~ (^|[^>])\>\|?[[:space:]]*[^\;\&\|\<\>]*"$d"/([^[:space:]\;\&\|\<\>]*/)?"$n" ) || $c =~ (^|[^A-Za-z0-9_-])(cp|rsync|install|ln)[[:space:]][^\;\&\|]*[[:space:]]$p$q[[:space:]]*($|[\;\&\|\)#]|[12]?\>) || $c =~ (^|[^A-Za-z0-9_-])tee[[:space:]]+([^-[:space:]\;\&\|][^\;\&\|]*[[:space:]])?$p ]]
}
mode_own_edit() {  # mode_own_edit SECONDS-GONE, the hook's JSON in INPUT: prints a refusal when a line the user told would be lost without their answer
  local GONE="${1:-0}" tool f files=() line text old new rest sid name lost="" dir N FT no="" i cmd="" OWN_TEAM="" q=0 record='not run. Ask mode is on, and this would change or remove the record of this session, where the answers of the user are read. Reading it is allowed.'
  load_settings; setting mode auto; [ "$V" = ask ] || return 0
  [ "${#INPUT}" -le 500000 ] || { own_late now; return 0; }
  setting company_notes ""; OWN_TEAM="${V/#\~\//$H/}"
  jfield session_id; clean_id "$V"; sid="$ID"
  jfield tool_name; tool="$V"
  # edits made on the notes page count as the user's answer (page-edit.sh): only the prompt hook hands them over, a session does not write them itself
  case "$tool" in Bash|PowerShell) jfield command ;; *) jfield file_path ;; esac
  shopt -s nocasematch; [[ $V == *page-edits.md* || $V == *page.key* ]]; i=$?; shopt -u nocasematch
  [ "$i" = 0 ] && { own_deny "not run. Ask mode is on, and edits from the notes page come from the user alone: they copy them there and paste them. For edits that wait, run \"si.sh page-edit\"."; return 0; }
  # nor does it write down itself that the user said yes: the prompt hook does (ok_given). own_writes looks byte by byte: with UTF-8 the bash of a Mac needs ten times as long
  shopt -s nocasematch; [[ $V =~ self-improve[^[:space:]]*fails|\.asks || ( $tool =~ ^(Bash|PowerShell)$ && $V =~ si\.(sh|ps1)[^[:alnum:][:space:]]*[[:space:]]+[^[:alnum:][:space:]]*prompt ) ]]; i=$?; shopt -u nocasematch
  [ "$i" = 0 ] && { [ "$tool" = Bash ] && ( LC_ALL=C; own_writes "$V" ) && return 0      # nothing in it is run, and no notes are where it writes
    own_deny "not run. Ask mode is on, and whether the user said yes is noted by the plugin's own hook alone. To save something, use the note command: it says what is missing."; return 0; }
  case "$tool" in
    Bash|PowerShell)
      # the note command is told by Claude Code itself which session it runs in; that is not to be changed on the way, nor is it for other apps here
      jfield command; own_bare "$V" "$tool"; cmd="$N"
      if [[ $cmd == *si.sh* && $cmd =~ (CLAUDECODE|CLAUDE_CODE_SESSION|agent-save|(^|[^A-Za-z])env[[:space:]]) || $cmd == *agent-notes.sh* ]]; then
        own_deny "not run. Ask mode is on. In Claude Code notes are changed with \"si.sh note\", without env, CLAUDECODE or CLAUDE_CODE_SESSION_ID in front, and not the way other apps save."; return 0
      fi
      [ -n "$sid" ] && own_record "$cmd" && { own_deny "$record"; return 0; }
      hook_dir; repo_root "$DIR"; files=("$RULES"/*.md "$COLD"/*.md "$DIR/CLAUDE.local.md"); [ "$R" -ef "$DIR" ] || files+=("$R/CLAUDE.local.md") ;;
    *) jfield file_path; files=("${V//\\\\//}")
      shopt -s nocasematch; [[ -n $sid && $files == */.claude/projects/*/"$sid".jsonl ]]; i=$?; shopt -u nocasematch
      [ "$i" = 0 ] && { own_deny "$record"; return 0; } ;;
  esac
  for f in "${files[@]}"; do
    name="${f##*/}"
    [ -f "$f" ] || continue
    read_lines "$f"
    [ "$name" = CLAUDE.local.md ] || [[ ${L[0]:-} == *"$MARK"* ]] || continue
    case "$tool" in
      Bash|PowerShell) dir=""; case "$f" in "$RULES"/*) dir=".claude/rules" ;; "$COLD"/*) dir="self-improve/notes" ;; esac
        own_late && return 0
        own_a1 "$name"; own_shell "$cmd" "$N" "$dir"; i=$?; shopt -u nocasematch; [ "$i" = 0 ] || continue; text="" ;;
      Write) jfield content; text="$V" ;;
      *) # Edit, and MultiEdit with its list: every old text in turn, as the tool will do it
        text=""
        for line in "${L[@]}"; do own_json "$line"; text+="$N\\n"; done
        rest="$INPUT"; local INPUT="$INPUT"
        while [[ $rest == *'"old_string"'* ]]; do
          own_late && return 0
          rest="${rest#*\"old_string\"}"; [ "$tool" = Edit ] || INPUT="\"old_string\"$rest"
          jfield old_string; old="$V"; jfield new_string; new="$V"
          [ -n "$old" ] || continue
          i="$q"; if [ "$q" = 1 ] || [[ $text != *"$old"* ]]; then      # the Edit tool then takes curly and straight quotes for the same: all are made straight here, and in the lines below
            q=1; own_straight "$text" '\"'; text="$N"; own_straight "$old" '\"'; old="$N"; own_straight "$new" '\"'; new="$N"
            [[ $text == *"$old"* ]] || continue
          fi
          if [ "$i" = 1 ] || [[ $INPUT =~ \"replace_all\"[[:space:]]*:[[:space:]]*true ]]; then      # behind an edit that made them straight it cannot be told which place is meant: all count
            line=""; while [[ $text == *"$old"* ]]; do own_late && return 0; line+="${text%%"$old"*}$new"; text="${text#*"$old"}"; done; text="$line$text"
          else text="${text%%"$old"*}$new${text#*"$old"}"; fi
        done ;;
    esac
    for line in "${L[@]}"; do                              # each line that would go has to be one the user asked about
      own_line "$line" || continue
      own_late && return 0
      N="$line"; [ "$q" = 0 ] || own_straight "$line" '"'
      own_has "$text" "$N" && continue
      [ -n "$no" ] || { no=1; [ -n "$sid" ] && own_talk "$sid" && no=0; }
      [ "$no" = 0 ] && own_request "$line" "${name%.md}" || { lost="$line"; break 2; }
    done
  done
  [ -n "$lost" ] || return 0
  own_shown "$lost"
  own_deny "not written. Ask mode is on, and the user told you this line of $name, which would be changed or lost: \"$FT\". It changes only after their answer. If they have not been asked, end your reply with a Proposed: line that gives the old text and the new one, and wait. If they have agreed, use the note command of the capture-knowledge skill with --replace or --remove, --ok and --answer \"<their words>\". Other lines of the file can still be edited."
}
own_late() {  # true, with a refusal, when the hook's time is nearly over, or at once with "now"
  [ -n "${1:-}" ] || [ $((SECONDS + GONE)) -ge 15 ] || return 1      # LATE_AT of secret-guard.sh, which has used GONE of it
  own_deny "not run. Ask mode is on, and this is more than could be checked in time for the lines the user told. Do it in smaller parts."
}
own_deny() { jstr "self-improve: $1"; printf '{"hookSpecificOutput":{"hookEventName":"PreToolUse","permissionDecision":"deny","permissionDecisionReason":%s}}\n' "$J"; }
