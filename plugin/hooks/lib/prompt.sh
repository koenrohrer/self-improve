# self-improve helper, one part: the reminder on a request, only when the request calls for one. si.sh loads it and says for which commands.

# ---------- UserPromptSubmit ----------
flat_words() {  # flat2 = the request as plain words between blanks. Word by word on a Mac: replacing in the whole text takes its old bash 11 s at 6 KB
  local w IFS=$' \t\n'
  [ "${BASH_VERSINFO[0]}" -gt 3 ] && { flat2=" ${prompt//[^A-Za-z0-9_-]/ } "; return; }
  set -f; flat2=" "; for w in $prompt; do flat2+="${w//[^A-Za-z0-9_-]/ } "; done; set +f
}
mode_prompt() {
  read_input
  # What Claude Code itself or another session sends arrives here like a message. It is no request, and in ask mode no answer to what was proposed
  local sid cwd prompt extra="" once_clause="" auto='"prompt"[[:space:]]*:[[:space:]]*"(\\n|[[:space:]])*(<task-notification>|\[SYSTEM NOTIFICATION - NOT USER INPUT\]|<cross-session-message[[:space:]>])'
  [[ ${INPUT:0:8000} =~ $auto || $INPUT == *'</side-sessions-event>"'* ]] && return 0
  jfield session_id; clean_id "$V"; sid="$ID"
  # Second chance: last turn a command failed and nothing was saved after it, or the reply read like a gotcha.
  # The count of failed commands is per turn, so it starts again here.
  local second=0 acked=0 ff="$SI/fails/$sid" sv
  if [ -n "$sid" ]; then
    if [ -s "$ff" ]; then [ "$LOG" -nt "$ff" ] || second=1; : > "$ff" 2>/dev/null; fi
    if [ -s "$ff.said" ]; then
      IFS= read -r sv < "$ff.said"
      if [ "$sv" = 2 ]; then [ "$LOG" -nt "$ff.said" ] || acked=1; else second=1; fi
      : > "$ff.said" 2>/dev/null
    fi
  fi
  # For "undo that": was anything saved in the turn before this one? The marker holds the time of the previous prompt.
  local savedlast=-1 at="$SI/fails/$sid.at"
  if [ -n "$sid" ] && [ -d "$SI" ]; then
    if [ -f "$at" ]; then savedlast=0; [ -f "$LOG" ] && [ "$LOG" -nt "$at" ] && savedlast=1; fi
    [ -d "$SI/fails" ] || mkdir -p "$SI/fails" 2>/dev/null
    : > "$at" 2>/dev/null
    printf '=\n' >> "$ff.asks" 2>/dev/null      # a new message, for ok_given in lib/own.sh: what was proposed before it can be agreed to, and a yes marked before it no longer counts
  fi
  jfield cwd; cwd="${V//\\\\//}"
  local LC_ALL=C      # bytes, not characters: for 40,000 letters the patterns below take 0.1 s instead of 4 on Linux, 1 instead of 4 in Git Bash
  # A long paste: only its start and its end are looked at, each up to a space, so that no escape is cut in two. Git Bash
  # takes ten seconds for 500 KB, and the hook is stopped after five. Session and folder come from the whole input, above.
  # Its patterns need 30 to 50 ms each for 32,000 characters, so there it looks at less.
  local part=16000; [[ $OSTYPE == msys* || $OSTYPE == cygwin* ]] && part=6000
  long_prompt || { jfield prompt; prompt="$V"; }
  if [ "${#prompt}" -gt 40000 ]; then
    local head="${prompt:0:$part}" tail="${prompt:$((${#prompt} - part))}"
    prompt="${head% *} \\n ${tail#* }"
  fi
  # The text still has its JSON escapes. Without a blank behind it the n of a line end sticks to the first word of the next
  # line ("nfrom now on"). A curly apostrophe is three bytes and the patterns want one. sed, because a Mac's bash needs seconds to replace a thousand of them itself.
  if [[ $prompt == *'\n'* || $prompt == *’* ]]; then
    V="$(printf '%s' "$prompt" | sed 's/\\n/\\n /g; s/’/'"'"'/g' 2>/dev/null)"; [ -n "$V" ] && prompt="$V"
  fi
  today
  load_settings
  [ -n "$sid" ] && [ -f "$SI/sessions/$sid.team-new" ] && ! paused "$sid" && bash "$SRC" team-news "$sid"      # the team's notes changed while this session was open (lib/team.sh)

  shopt -s nocasematch
  # A request copied from the notes page. It is the user's own instruction about one saved line, so it
  # holds in either mode and also while saving is paused; it is not a fact to save and not a routine.
  if [[ $prompt =~ ^[[:space:]]*(Remove[[:space:]]this[[:space:]]note[[:space:]]from|Change[[:space:]]this[[:space:]]note[[:space:]]in)[[:space:]] ]]; then
    local what='the user wants one saved note removed. If the file named is a notes file (its first line says "managed by self-improve") or a CLAUDE.local.md, delete exactly that line and nothing else, add a line to the change log (~/.claude/self-improve/log.md) with the removed text, and reply in one line that starts with "Saved: removed"'
    [[ $prompt =~ ^[[:space:]]*Change ]] && what='the user wants one saved note reworded. If the file named is a notes file (its first line says "managed by self-improve") or a CLAUDE.local.md, replace exactly that line with the wording after "to:", ending in "('"${T:0:7}"', told by user)", add a line to the change log (~/.claude/self-improve/log.md) with the old and the new text, and reply in one line that starts with "Saved: changed". If nothing follows "to:", ask for the new wording and change nothing yet'
    shopt -u nocasematch
    printf '%s\n' "self-improve: this request was copied from the notes page: $what. If that line is not in the file, say so and change nothing: the page was older than the notes. For any other kind of file, refuse. Do not save the quoted text as a new note. All of this holds while saving is paused or switched off too, the log line and the Saved: line included: the log is what lets the user undo it."
    return 0
  fi
  local idnote="" pausenote="" direct=0 plug=""
  if [ -n "$sid" ] && [[ $prompt =~ ^[[:space:]]*(pause|unpause|resume)[[:space:].!]*$ || $prompt =~ (pause|unpause|resume)[[:space:]]+(saving|self-improve|the[[:space:]]plugin|learning|remembering) || $prompt =~ paus.{0,24}(sav|self-improve|plugin|session|repo) || $prompt =~ save[[:space:]]in[[:space:]]this[[:space:]]repo|(start|turn|switch)[[:space:]].{0,16}saving|off[[:space:]]the[[:space:]]record|((don.?t|do[[:space:]]not|stop|no|nothing|without|never)[[:space:]].{0,24}(sav|remember|record|learn|note)) ]]; then
    pausenote="use the pause skill so that it is recorded and holds for the whole session; a reply alone does not record it. Session id for the pause skill: $sid."
    idnote=" If this request asks to stop or resume saving, $pausenote"
  fi
  [[ $prompt =~ ^[[:space:]]*/ || $prompt =~ self-improve|skill|undo|save[[:space:]]automatically|keep[[:space:]]asking|(auto|ask)[[:space:]]mode|resume[[:space:]]saving|my[[:space:]]notes|notes[[:space:]]page|have[[:space:]]you[[:space:]]saved|did[[:space:]]you[[:space:]]learn|learn[[:space:]]from[[:space:]](our|my|the|these)[[:space:]](code[[:space:]])?(reviews?|prs?|pull[[:space:]-]requests?|review[[:space:]]comments)|learn[[:space:]](this|the)[[:space:]]repo|reviewers[[:space:]]keep|you[[:space:]]learned|weekly[[:space:]]digest|secret[[:space:]]guard|(remove|delete|forget|drop|correct|update|change)[[:space:]]+(the|that|this|my|your)[[:space:]]+(saved[[:space:]]+)?(note|notes|rule)([^a-z]|$)|forget[[:space:]]+that|look[[:space:]]back[[:space:]](over|at|on)|what[[:space:]](did|have)[[:space:]]you[[:space:]](miss|missed) ]] && direct=1   # a skill runs, or the plugin is addressed
  [ "$direct" = 1 ] && [ -z "$idnote" ] && plug=" This request is addressed to the plugin or runs a skill: handle it as asked; only saving on its own is off."
  if paused "$sid"; then
    shopt -u nocasematch
    printf '%s\n' "self-improve: saving is paused for this session at the user's request. Until they say \"resume saving\", work as if this plugin were not installed: write nothing to notes, skills, the change log or the state file, and do not bring the plugin up. If the user tells you a fact you would normally save, add the one line \`Not saved: saving is paused for this session.\` and nothing more about it. One exception: if the user explicitly asks you to remember or save something, save that one thing with the note command and its \`--asked\` option, and end with the lines it prints.$plug$idnote"
    return 0
  fi
  if repo_off "$cwd"; then
    shopt -u nocasematch
    printf '%s\n' "self-improve: saving is switched off for this repo at the user's request. Until they say \"save in this repo again\", work as if this plugin were not installed: write nothing to notes, skills, the change log or the state file, and do not bring the plugin up. If the user tells you a fact you would normally save, add the one line \`Not saved: saving is off in this repo.\` and nothing more about it. One exception: if the user explicitly asks you to remember or save something, save that one thing with the note command and its \`--asked\` option, and end with the lines it prints.$plug$idnote"
    return 0
  fi

  load_state
  [ "${#ONCE[@]}" -gt 0 ] && once_clause=' or that is on your done-once list'
  if [ "$second" = 1 ]; then setting found_nudge on; [ "$V" = off ] || extra+=" $SECOND_NOTE"; fi
  [ "$acked" = 1 ] && extra+=" $ACK_NOTE"
  if [ -n "$sid" ] && [ -f "$SI/sessions/$sid.compacted" ]; then rm -f "$SI/sessions/$sid.compacted" 2>/dev/null; extra+=" $COMPACT_NOTE"; fi
  if [ "$savedlast" = 0 ] && [[ $prompt =~ ^[[:space:]]*((please|pls|ok|okay|no|actually)[,[:space:]]+)*undo([[:space:]]+(that|it|this|the[[:space:]]last[[:space:]](one|change|thing)))?[[:space:].!]*$ ]]; then
    extra+=" Nothing was saved during your previous turn, so \"undo\" most likely means the work you just did (the files you changed), not a note. Do not remove or revert an older note for it. If the user could mean a note, ask which one."
  fi

  # The full reminder is only sent when something in the request calls for it. An ordinary
  # coding request gets one short line instead: a list of things to check tempts Claude to
  # report that nothing was saved, and so does no line at all (both measured).
  local fact=0 stated=0 proc=0 again=0 unread=0 own=0
  shopt -u nocasematch
  [[ $prompt =~ (^|[^A-Za-z0-9_])[A-Z][A-Z0-9]+_[A-Z0-9_]+ ]] && fact=1        # an ENV_STYLE name: often a fact about the setup
  shopt -s nocasematch
  [[ $prompt =~ ^[[:space:]]*(no|nope|incorrect|wrong)[,.![:space:]] || $prompt =~ use[[:space:]].{1,30}[[:space:]]not[[:space:]] || $prompt =~ ^[[:space:]]*[^[:space:]]+[[:space:]]not[[:space:]] || $prompt =~ [[:space:]]not[[:space:]]+- ]] && fact=1   # a correction
  [[ $INPUT == *'"prompt"'* ]] || unread=1                                 # could not read the request: play safe
  # the user states a fact, a convention or a correction
  if [[ $prompt =~ (^|[^a-z])(fyi|heads[[:space:]-]?up|remember|note[[:space:]]that|so[[:space:]]you[[:space:]]know|for[[:space:]]the[[:space:]]record|for[[:space:]]reference|keep[[:space:]]in[[:space:]]mind|one[[:space:]]more[[:space:]]thing|by[[:space:]]the[[:space:]]way|btw|from[[:space:]]now[[:space:]]on|going[[:space:]]forward|in[[:space:]]future|for[[:space:]]the[[:space:]]future|next[[:space:]]time|by[[:space:]]convention|the[[:space:]]convention|our[[:space:]](team|company|org|convention|standard|policy|process|rule)|company[[:space:]](policy|standard)|save[[:space:]](that|this|it)|we[[:space:]](always|never|usually|normally|only|use|don.?t|do[[:space:]]not|prefer|tag|name|call|keep|store|route|deploy|ship|have[[:space:]]to|must)|always[[:space:]]use|never[[:space:]]use|(is|are)[[:space:]](named|called|kept|stored)|go(es)?[[:space:]]through|that.?s[[:space:]](wrong|not[[:space:]]right|incorrect)|actually,?[[:space:]]+(we|it.?s|that.?s|no|use)[[:space:]]|i[[:space:]]prefer|i.?d[[:space:]]rather|i[[:space:]]want[[:space:]]you[[:space:]]to|tell[[:space:]]me[[:space:]]when|are[[:space:]]now[[:space:]]|is[[:space:]]now[[:space:]](named|called|kept|stored|in|at|on)|no[[:space:]]longer|that.?s[[:space:]]our|ha(s|ve)[[:space:]]to[[:space:]]be|(names?|naming)[[:space:]](are|is|follow|use|must|should|convention)|in[[:space:]](kebab|snake|camel|pascal)[[:space:]-]?case|(every|each|all|any)[[:space:]]+([a-z0-9_-]+[[:space:]]+){1,3}(needs?|must|gets?|has[[:space:]]to|have[[:space:]]to|should|requires?)[[:space:]]|(every|each)[[:space:]]+[a-z_-]+[[:space:]]+[a-z]{2,}s[[:space:]]|should[[:space:]]be[[:space:]].{1,60}[[:space:]]not[[:space:]]|now,?[[:space:]]not[[:space:]]|,[[:space:]]not[[:space:]](a|an|the|in|on|at|by)[[:space:]]) || $prompt =~ \<[a-z][a-z0-9_-]*\>[^[:space:]]*\<[a-z][a-z0-9_-]*\> \
     || $prompt =~ ^[[:space:]]*(every|each)[[:space:]] || $prompt =~ (^|[^a-z])no[[:space:]]+[a-z-]+([[:space:]]+[a-z-]+)?,[[:space:]]+no[[:space:]]+[a-z] || $prompt =~ ^[[:space:]]*for[[:space:]]+(the|our|all|every)[[:space:]]+[^:?]{1,40}:[[:space:]] ]]; then
    # the last three: a rule that opens with "every ..." or "each ...", a list of the form "no file names, no ticket
    # numbers", and a format given as "for the weekly numbers: ..."
    fact=1; stated=1
  fi
  # The user says what they themselves prefer, dislike, avoid or cannot have ("I prefer written material over
  # videos", "I'm allergic to peanuts", "I never use the mouse"). Words that tie it to the task at hand ("this
  # one", "for now", "today", "I don't like that name") switch the cue off: that is a wish about one task.
  if [[ $prompt =~ (^|[^a-z])i(.m|[[:space:]]+am)?[[:space:]]+((really|strongly|absolutely|firmly|generally|usually|normally|mostly|always|strictly|personally|just|also|much|definitely|have|do)[[:space:]]+)*(prefer|dislike|hate|loathe|detest|avoid|refuse|like|love|use|work|keep|read|write|review|can.?t[[:space:]]stand|cannot[[:space:]]stand|(not|don.?t|never|only|always)[[:space:]]+(like|enjoy|eat|drink|use|wear|watch|buy|read|play)|not[[:space:]]+(a[[:space:]]+fan|interested|comfortable)|allergic|vegan|vegetarian|([a-z-]+[[:space:]]+)?colou?r.?blind|dyslexic|(an?|no)[[:space:]]+([a-z]+[[:space:]]+)?(aversion|allergy|intolerance|phobia|fear|preference|interest|sensitivity|objection)|follow[[:space:]]+an?[[:space:]])([^a-z]|$) ]] \
     && [[ ! $prompt =~ (^|[^a-z])(this[[:space:]]+(one|time|once|pr|report|file|change)|for[[:space:]]+(now|today|this[[:space:]]+(one|time|pr|report|task|ticket|file|change))|just[[:space:]]+(this[[:space:]]+)?once|today|right[[:space:]]+now|here)([^a-z]|$) ]] \
     && [[ ! $prompt =~ (prefer|dislike|hate|like|love|enjoy|use|stand|avoid|read|write|review)[[:space:]]+(this|that|these|those|it|them)([^a-z]|$) ]] \
     && [[ ! $prompt =~ (^|[^a-z])i[[:space:]]+keep[[:space:]]+(getting|seeing|hitting|having|running|it|this|them)([^a-z]|$) ]] \
     && [[ ! $prompt =~ \?[[:space:]]*$ ]]; then
    own=1; stated=1
  fi
  # A standing instruction about how to work with the user: it opens with its condition ("if you're unsure ask
  # me one question at a time", "before any big refactor ..."), it is about a kind of output and not one piece of
  # it ("keep answers short", "use british spelling in docs and reports"), or it says what never to do unasked
  # ("don't touch files outside the repo without checking with me"). Measured on messages the patterns were not
  # written on, these were the statements the hook saw least often.
  if [ "$own" = 0 ] && [[ ! $prompt =~ \?[[:space:]]*$ ]] \
     && [[ $prompt =~ ^[[:space:]]*(please[[:space:]]+)?(if|when|whenever|before|after|every[[:space:]]+time|each[[:space:]]+time)[[:space:]]+(you|you.re|any|every|each|i[[:space:]]+ask)[[:space:]] \
          || $prompt =~ (^|[^a-z])(keep|make)[[:space:]]+(your[[:space:]]+|the[[:space:]]+)?(answers|replies|responses|explanations|summaries|commit[[:space:]]+messages|pr[[:space:]]+descriptions|comments|tables|diffs|messages|reports)([^a-z]|$) \
          || $prompt =~ don.?t[[:space:]].{1,60}[[:space:]]without[[:space:]]+(asking|checking|telling|my[[:space:]]) \
          || $prompt =~ [[:space:]]in[[:space:]]+((all|every|my|our)[[:space:]]+)?(docs|reports|commits|commit[[:space:]]+messages|prs|pull[[:space:]]+requests|comments|answers|replies|summaries|tickets)([[:space:]]+and[[:space:]]+[a-z]+)?([[:space:]]+please)?[[:space:].!]*$ \
          || $prompt =~ that.?s[[:space:]]+how[[:space:]]+(i|we)[[:space:]] \
          || $prompt =~ (give|show|tell)[[:space:]]+me[[:space:]].{1,40}[[:space:]]first[[:space:],] ]] \
     && [[ ! $prompt =~ (^|[^a-z])(this[[:space:]]+(one|time|once)|for[[:space:]]+(now|today)|just[[:space:]]+(this[[:space:]]+)?once|today|right[[:space:]]+now)([^a-z]|$) ]]; then
    own=2; stated=1
  fi
  if [ "$stated" = 1 ] && [[ $prompt =~ \?[[:space:]]*$ ]] && [[ $prompt =~ ^[[:space:]]*(what|which|who|whose|where|when|why|how|is|are|was|were|does|do|did|should|can|could|would|will|have|has)[[:space:]] ]] \
     && [[ ! $prompt =~ (^|[^a-z])(fyi|remember|note[[:space:]]that|from[[:space:]]now[[:space:]]on|going[[:space:]]forward|btw|by[[:space:]]the[[:space:]]way|for[[:space:]]the[[:space:]]record)([^a-z]|$) ]]; then
    fact=0; stated=0; own=0
  fi
  # For experiments: the line for a standing instruction on every prompt, whatever its words.
  [ "${SELF_IMPROVE_FORCE_CUE:-}" = how ] && { own=2; stated=1; }
  # The wide test (fact_cues: wide, or auto on a small model): any plain statement counts. A statement is a
  # request that is not a question, does not open with an instruction ("add", "run", "fix" ...) and says that
  # something is, has, goes, moved, expires and so on ("the growth review moved to tuesdays, so ...").
  if [ "$stated" = 0 ] && [ "$unread" = 0 ]; then
    setting fact_cues auto
    case "${SELF_IMPROVE_FACT_CUES:-}" in wide|normal) V="$SELF_IMPROVE_FACT_CUES" ;; esac      # for experiments: the setting, without a line in the settings file
    if [[ $V == wide ]] || { [[ $V != normal ]] && [ -n "$sid" ] && [ -f "$SI/sessions/$sid.small" ]; }; then
      local lead='^[[:space:]]*((and|so|ok|okay|now|then|also|but|please|pls|just|hey|hi|thanks|great|good|nice|yes|no|sure)[,.![:space:]]+)*'
      # "the build is red again", "the db is under maintenance this afternoon", "dynatrace is showing a spike":
      # true now, not next week. Words that tie a statement to the moment switch the wide test off.
      local moment=0
      [[ $prompt =~ (^|[^a-z])(again|today|tonight|tomorrow|yesterday|currently|right[[:space:]]+now|at[[:space:]]+the[[:space:]]+moment|just[[:space:]]+now|this[[:space:]]+(morning|afternoon|evening|week|sprint)|brb|about[[:space:]]+to|(is|are|am|i.m|it.s|that.s|there.s|we.re|they.re|you.re)[[:space:]]+(still[[:space:]]+)?[a-z]+ing)([^a-z]|$) ]] && moment=1
      # "release notes are for customers", "test fixtures are kept in tests/data": the first word could be an
      # instruction, but a noun phrase followed by is/are/has is a statement
      if [ "$moment" = 0 ] && [[ ! $prompt =~ \?[[:space:]]*$ ]] && [[ $prompt =~ ${lead}[a-z0-9-]+[[:space:]]+[a-z0-9-]+([[:space:]]+[a-z0-9-]+)?[[:space:]]+(is|are|was|were|has|have|isn.?t|aren.?t|starts?|ends?|needs?|goes|runs|happens?|gets?|means?|owns?|must)[[:space:]] ]] \
         && [[ ! $prompt =~ ${lead}(what|which|who|whose|where|when|why|how|is|are|was|were|does|do|did|should|can|could|would|will|have|has)[[:space:]] ]] \
         && [[ ! $prompt =~ ${lead}[a-z-]+[[:space:]]+(the|a|an|that|if|whether|it|this|these|those|my|our|your|all|every|each|for|to|in|on|up|out|me|us|them|what|which|how|why|where|when)[[:space:]] ]]; then
        fact=1; stated=1
      fi
      if [ "$stated" = 0 ] && [ "$moment" = 0 ] && [[ ! $prompt =~ \?[[:space:]]*$ ]] \
         && [[ ! $prompt =~ ^[[:space:]]*((and|so|ok|okay|now|then|also|but|please|pls|just|hey|hi|thanks|great|good|nice|yes|no|sure)[,.![:space:]]+)*(what|which|who|whose|where|when|why|how|is|are|was|were|does|do|did|should|can|could|would|will|have|has|show|list|explain|tell|describe|read|print|summari[sz]e|find|search|look|compare|count|see|open|add|run|rerun|fix|write|rewrite|create|make|update|change|remove|delete|review|prepare|upgrade|check|scale|roll|deploy|leave|take|put|set|get|give|let|lets|let.s|format|rename|move|clean|test|build|install|bump|backfill|undo|forget|stop|pause|resume|save|start|use|try|help|go|close|commit|push|pull|merge|generate|convert|refactor|implement|debug|document|draft|translate|plan|estimate|sort|filter|group|calculate|compute|plot|export|import|load|migrate|rotate|renew|restart|kill|enable|disable|turn|switch|keep|drop|skip|ignore|revert|restore|apply|send|post|call|query|select|insert|ship|release|publish|hotfix|provision|onboard|verify|validate|lint|analy[sz]e|investigate|figure|work|continue|do|finish|redo|retry|wrap|split|extract|inline|replace|swap|bring|pick|choose|answer|reply|respond|i[[:space:]]+(need|want|would)|i.d[[:space:]]+like|we[[:space:]]+need[[:space:]]+to)([^a-z]|$) ]] \
         && [[ $prompt =~ (^|[^a-z])(is|are|was|were|isn.?t|aren.?t|has|have|moved|goes|go|means?|expires?|owns?|belongs?|lives?|starts?|ends?|needs?|requires?|gets?|happens?|must|never|always|only)[[:space:]] ]]; then
        fact=1; stated=1
      fi
      # "we track p95 for latency", "we squash-merge every pull request": what the team does, said in the present
      # tense. "we need to ship", "we should", "we are behind" are about the moment or a plan.
      if [ "$stated" = 0 ] && [ "$moment" = 0 ] && [[ ! $prompt =~ \?[[:space:]]*$ ]] && [[ $prompt =~ (^|[^a-z])we[[:space:]]+[a-z-]+[[:space:]] ]] \
         && [[ ! $prompt =~ (^|[^a-z])we[[:space:]]+(need[[:space:]]+to|should|could|can|can.?t|will|won.?t|are|were|was|had|just|got|still|might|may|did|didn.?t|have|haven.?t|also|then|now)[[:space:]] ]]; then
        fact=1; stated=1
      fi
    fi
  fi
  # A named procedure, asked for tersely as an instruction ("release alpha 0.3.0", "now deploy
  # staging"). The hook notes it itself, so Claude has nothing to do the first time; a second
  # request then finds the line and becomes a skill. Questions and statements are not noted.
  local words=() stem="" line2 f covered=0 known=0 flat
  read -r -a words <<< "$prompt"
  if [ "${#words[@]}" -le 10 ] && [[ ! $prompt =~ \?[[:space:]]*$ && ! $prompt =~ (^|[[:space:]])(so|because|notes?|skills?)([[:space:]:,.!]|$) && ! $prompt =~ (^|[[:space:]])--[a-z] ]] && [[ ! $prompt =~ [[:space:]](it|this|that|them)[[:space:].!?]*$ ]] && [[ $prompt =~ ^[[:space:]]*((please|pls|now|ok|okay|then|and|just|go|lets|let.?s|run|do|start|cut|make|create|prepare|a|an|the|new|another)[[:space:]]+){0,3}(release|deploy|deployment|ship|publish|roll[[:space:]-]?back|roll[[:space:]-]?out|hotfix|migrate|migration|bump|backport|cherry.?pick|rotate|provision|onboard|upgrade|promote|backfill|fail.?over|cut.?over|restore|back[[:space:]-]?up|renew|revoke|decommission|retire|archive|offboard|drain|scale|resync|reindex|rebuild|restart|redeploy|snapshot|purge|tear[[:space:]-]?down|spin[[:space:]-]?up|replay|reprocess|rebalance|cordon|uncordon)([[:space:]]|$) ]]; then
    proc=1
    stem="${BASH_REMATCH[3]}"; stem="${stem//[ -]/}"; stem="${stem:0:6}"
    if [ -n "$sid" ] && [ ! -f "$SI/sessions/$sid" ]; then mkdir -p "$SI/sessions" 2>/dev/null && : > "$SI/sessions/$sid" 2>/dev/null; fi
    for line2 in "${ONCE[@]}"; do
      flat="${line2#*\"}"; flat="${flat%\"*}"; flat="${flat//[ -]/}"
      [[ $flat == *"$stem"* ]] && known=1
    done
    if [ "$known" = 0 ]; then
      for f in "$D"/skills/*/SKILL.md "${cwd:-.}"/.claude/skills/*/SKILL.md; do
        [ -f "$f" ] || continue
        skill_head "$f"; flat="${HEAD//[ -]/}"
        [[ $flat == *"$stem"* ]] && { covered=1; break; }
      done
      if [ "$covered" = 0 ] && [ -f "$STATE" ] && [ "${#ONCE[@]}" -lt 15 ]; then
        local has_head=0 repo="${cwd%/}"; repo="${repo##*/}"
        for line2 in "${ST[@]}"; do [[ $line2 == "## Done once"* ]] && has_head=1; done
        # Never let a secret reach the state file this way. Only plain words and version numbers
        # are written; anything else becomes "...". When the request mentions a password, key or
        # token, only the procedure word, small words and environment names are kept, so that
        # "rotate the search-prod key" is still remembered as a procedure.
        local text="" risky=0 w keep
        [[ $prompt =~ passw|secret|token|api.?key|bearer|credential|:// || $prompt =~ (^|[^a-z])(pw|pwd|pass|passphrase|pin|otp|auth|keys?|login|creds?)([^a-z]|$) ]] && risky=1
        for w in "${words[@]}"; do
          w="${w%[,.!;:]}"; keep="..."
          if [ "$risky" = 1 ]; then
            [[ $w =~ ^(please|pls|now|ok|okay|then|and|just|go|lets|run|do|start|cut|make|create|prepare|a|an|the|new|another|our|my|for|to|in|on|of|all|every|with|prod|production|staging|stage|dev|test|qa|sandbox|keys?|tokens?|secrets?|passwords?|credentials?|api|release|deploy|deployment|ship|publish|roll|back|out|rollback|rollout|hotfix|migrate|migration|bump|backport|cherry-pick|rotate|provision|onboard|upgrade|promote|backfill|failover|cutover|restore|backup|up|renew|revoke|decommission|retire|archive|offboard|drain|scale|resync|reindex|rebuild|restart|redeploy|snapshot|purge|tear|down|teardown|spin|replay|reprocess|rebalance|cordon|uncordon)$ ]] && keep="$w"
          elif [[ $w =~ ^[A-Za-z][A-Za-z_-]{0,15}$ || $w =~ ^v?[0-9]{1,4}(\.[0-9]{1,4}){0,3}(-?[A-Za-z]{1,8}[0-9]{0,3})?$ ]]; then keep="$w"; fi
          [ "$keep" = "..." ] && [[ $text == *"..." ]] && continue        # one "..." for a run of hidden words
          text+="${text:+ }$keep"
        done
        if [ "$has_head" = 1 ] && is_date "$T"; then
          add_line "$STATE" "- $T asked: \"$text\" (repo: ${repo:-unknown})"
        fi
      fi
    fi
  fi
  # a possible repeat: a short follow-up in a session that already ran a procedure, or the request says "again"
  if [ "$proc" = 0 ] && [ -n "$sid" ] && [ -f "$SI/sessions/$sid" ]; then
    # "beta 1.1.0 too", "now the gamma package", "gamma 2.0.0": short, and it points back or names a version
    if [ "${#words[@]}" -le 6 ] && [[ $prompt =~ (^|[[:space:]])(too|also|now|next|and|then|same|other|another)([[:space:],.!?]|$) || $prompt =~ [0-9]+\.[0-9]+ ]]; then again=1; fi
  fi
  # Requests the pattern above does not know ("set up the legal team on the gateway"). The hook
  # keeps the plain words of recent requests in seen.log. When a request resembles one from an
  # earlier session, the earlier one goes on the done-once list and this one counts as a repeat.
  # Questions, statements of fact and requests to the plugin are not kept. A request that names a
  # key, token or password ("add a page called api-keys ...", "create a virtual key for the growth
  # team") is kept only up to that word, and only when the verb is followed by "a", "the" or the
  # like, so that nothing which reads as if it carries the value is kept ("use X as the token",
  # "make X the new key", "the key is X", "log in with X").
  if [ "$proc" = 0 ] && [ "$direct" = 0 ] && [ "$stated" = 0 ] && [ "${#words[@]}" -le 40 ] \
     && [[ ! $prompt =~ ^[[:space:]]*((and|so|ok|okay|now|then|also|but)[[:space:]]+)?(what|which|who|whose|where|when|why|how|is|are|was|were|does|do|did|should|show|list|explain|tell|describe|read|print|summari[sz]e|find|search|look|compare|count|see|open)([^a-z]|$) ]] \
     && [[ ! $prompt =~ \?[[:space:]]*$ || $prompt =~ ^[[:space:]]*(can|could|would|will)[[:space:]]+you[[:space:]] ]] \
     && [[ ! $prompt =~ :// ]]; then
    local mine mn hit="" hd hs hr hw head cov bang=0 nprev=0 mark="!" lead req="$prompt" rw rn=0
    if [[ $prompt =~ passw|secret|token|api.?key|bearer|credential || $prompt =~ (^|[^a-z])(pw|pwd|pass|passphrase|pin|otp|auth|keys?|login|creds?)([^a-z]|$) ]]; then
      req=""
      for rw in "${words[@]}"; do
        rw="${rw%[,.!;:?]}"
        [ "$rn" = 0 ] && [[ $rw =~ ^(please|pls|now|ok|okay|then|and|just|also)$ ]] && continue
        rn=$((rn + 1))
        [ "$rn" = 1 ] && [[ $rw =~ ^(use|using|with|put|enter|type|try|paste|set|log|login|sign|export|pass|here|this|that|my|our|the|its?)$ ]] && { req=""; break; }
        [ "$rn" = 2 ] && [[ ! $rw =~ ^(a|an|the|new|another|all|every|each)$ ]] && { req=""; break; }
        [[ $rw =~ ^(as|is|are|was|be|with|using|equals?)$ || $rw == *[=:]* ]] && { req=""; break; }
        req+="${req:+ }$rw"
        if [[ $rw =~ passw|secret|token|api.?key|bearer|credential || $rw =~ ^(pw|pwd|pass|passphrase|pin|otp|auth|keys?|login|creds?)$ ]]; then rn=-1; break; fi
      done
      [ "$rn" = -1 ] || req=""
    fi
    local okey hk
    opening_key "$req"; okey="$OKEY"
    plain_words "$req"; mine="$OUT"; mn="$N"
    [ "$mn" -ge 4 ] || okey=""
    if [ "$mn" -ge 3 ]; then
      for line2 in "${ONCE[@]}"; do
        flat="${line2#*\"}"; flat="${flat%\"*}"
        if [ -n "$okey" ]; then opening_key "$flat"; [[ $okey == "$OKEY" ]] && { known=1; break; }; fi
        plain_words "$flat"
        alike "$mine" "$mn" "$OUT" "$N" && { known=1; break; }
      done
      if [ "$known" = 0 ] && [ -f "$SI/seen.log" ]; then
        read_lines "$SI/seen.log"
        for line2 in "${L[@]}"; do
          # taking a line apart takes 1 to 2 ms, so first: does it hold what makes two requests alike, the first word and one more, or the opening?
          w=""; [[ $line2 == *"${mine%% *}"* ]] && for w in ${mine#* } ""; do [[ -n $w && $line2 == *"$w"* ]] && break; done
          [ -n "$w" ] || { [ -n "$okey" ] && [[ $line2 == *"$okey"* ]]; } || continue
          hk=""
          IFS=$'\t' read -r hd hs hr hw hk <<< "$line2"
          [ -n "$hw" ] || continue
          plain_words "$hw"
          if [ "$hs" = "${sid:-none}" ]; then
            # the same kind of request earlier in this session: a possible repeat, nothing to write down
            [ -n "$sid" ] && { alike "$mine" "$mn" "$OUT" "$N" || { [ -n "$okey" ] && [[ $okey == "$hk" ]]; }; } && again=1
            continue
          fi
          if alike "$mine" "$mn" "$OUT" "$N" || { [ -n "$okey" ] && [[ $okey == "$hk" ]]; }; then
            # "!" marks a request that was put on the list once already, "!!" one that was put there
            # twice. It is raised a second time only when a third session asks, and never again.
            if [ "$hs" = "!!" ]; then bang=2
            elif [ "$hs" = "!" ]; then [ "$bang" -lt 1 ] && bang=1
            else nprev=$((nprev + 1)); [ -z "$hit" ] && hit="$line2"; fi
          fi
        done
        [ "$bang" = 2 ] && hit=""
        [ "$bang" = 1 ] && [ "$nprev" -lt 2 ] && hit=""
      fi
      if [ -n "$hit" ]; then
        # A skill may cover it by now: most of the request's words are in the skill's head, and at
        # least one of them is in its name ("add-gateway-team" for "set up the tax team on the
        # gateway"). The name test keeps an unrelated skill that happens to share two common words
        # ("fix", "test" in a commit-message skill) from hiding the request for good.
        local nm nmhit
        for f in "$D"/skills/*/SKILL.md "${cwd:-.}"/.claude/skills/*/SKILL.md; do
          [ -f "$f" ] || continue
          cov=0; nmhit=0
          skill_head "$f"
          head=" ${HEAD//[^A-Za-z_-]/ }"; nm=" ${SNAME//[^A-Za-z_]/ }"
          for w in $mine; do
            [[ $head == *" $w"* ]] && cov=$((cov + 1))      # a word, or the start of one ("month", "monthly")
            [[ $nm == *" $w"* ]] && nmhit=1
          done
          [ "$nmhit" = 1 ] && [ "$cov" -ge $(( (mn * 6 + 9) / 10 )) ] && { covered=1; break; }
        done
        if [ "$covered" = 0 ] && [ -f "$STATE" ] && [ "${#ONCE[@]}" -lt 15 ]; then
          hk=""
          IFS=$'\t' read -r hd hs hr hw hk <<< "$hit"
          # a request recognised by its opening goes on the list with that opening in front, so that the list
          # itself shows what the routine is and the next request is matched against it
          local shown="$hw"
          if [ -n "$hk" ] && [[ $okey == "$hk" ]]; then
            shown="$hk"
            for w in $hw; do [[ " $hk " == *" $w "* ]] || shown+=" $w"; done
          fi
          if is_date "$hd" && add_line "$STATE" "- $hd asked: \"$shown\" (repo: ${hr:-unknown})"; then
            known=1; once_clause=' or that is on your done-once list'
            lead="A similar request from an earlier session (\"$shown\") was just put on the done-once list."
            [ "$bang" = 1 ] && { mark="!!"; lead="This is at least the third session with a request like \"$hw\"; its done-once line was removed before and is back now. Look again."; }
            extra+=" $lead It is a routine, and becomes a skill, when the same list of places or commands applies every time with another name (a new job: module, registry entry, docs row, test). It is not one when the work differs each time (fix a test, add a function), when it is a question, or when it is a single command: then remove that line and say nothing about it. What is non-obvious about a single command is a note, not a skill."
            printf '%s\t%s\t%s\t%s\t%s\n' "$T" "$mark" "${hr:-unknown}" "$hw" "$hk" >> "$SI/seen.log" 2>/dev/null
          fi
        fi
      fi
      if is_date "$T" && [ -d "$SI" ]; then
        local repo2="${cwd%/}"; repo2="${repo2##*/}"
        printf '%s\t%s\t%s\t%s\t%s\n' "$T" "${sid:-none}" "${repo2:-unknown}" "$mine" "$okey" >> "$SI/seen.log" 2>/dev/null
      fi
    fi
  fi
  [ "$known" = 1 ] && again=1               # the same kind of procedure is already on the done-once list
  [[ $prompt =~ (^|[^a-z])(again|same[[:space:]](as|for|thing|way)|as[[:space:]]before|like[[:space:]](last|before)|once[[:space:]]more|another[[:space:]]one|as[[:space:]]well|also[[:space:]]for|ditto|likewise)([^a-z]|$) || $prompt =~ [[:space:]]too[[:space:].!]*$ ]] && again=1
  shopt -u nocasematch

  # Due dates: the hook moves them, Claude only writes the text.
  if [ -f "$STATE" ] && is_date "$T"; then
    local due first digest_on have=0 line d
    setting digest on; digest_on="$V"
    state_get digest_due; due="$V"
    if [ "$digest_on" != off ] && is_date "$due" && [[ ! $T < $due ]]; then
      add_days "$due" -7; first="$OUT"      # the day the last digest was due, or the install day
      read_lines "$LOG"
      for line in "${L[@]}"; do
        d="${line:2:10}"
        if [[ $line == "- "* ]] && is_date "$d" && [[ ! $d < $first && ! $d > $T ]]; then have=1; break; fi
      done
      add_days "$T" 7
      if state_set digest_due "$OUT" "$DIGEST_NOTE"; then
        if [ "$have" = 1 ]; then
          extra+=" The weekly digest is due: after the task, read the digest skill and end your reply with the weekly digest for $first to $T. Its date has already been moved."
        elif [ -d "$D/projects" ] && [ -n "$(find "$D/projects" -mindepth 2 -maxdepth 2 -name '*.jsonl' -mtime -9 2>/dev/null | head -n 1)" ]; then
          # a week in which nothing was saved has no digest, and is the week a look back is most likely to find something in
          extra+=" A weekly look back is due (nothing was saved this week, so there is no digest): after the task, read the digest skill's paragraph on the short look back and do only that, for $first to $T. If it finds nothing, add nothing and do not mention it. Its date has already been moved."
        fi
      fi
    fi
    state_get cleanup_due; due="$V"
    if is_date "$due" && [[ ! $T < $due ]]; then
      if has_notes; then
        local asks_check=0
        shopt -s nocasematch
        [[ $prompt =~ (clean[[:space:]]*up[[:space:]]+my[[:space:]]+notes|check[[:space:]]+my[[:space:]]+notes|notes-cleanup|are[[:space:]]+my[[:space:]]+notes[[:space:]]+still[[:space:]]+right|prune[[:space:]]+what[[:space:]]+you) ]] && asks_check=1
        shopt -u nocasematch
        if [ "$asks_check" = 1 ]; then      # the request is the notes check itself: no reminder, and the next check is due 30 days from today. The script sets the date here, so that it does not hang on a step the session may leave out
          add_days "$T" 30
          state_set cleanup_due "$OUT" "$CLEANUP_NOTE"
        else
          add_days "$T" 7
          state_set cleanup_due "$OUT" "$CLEANUP_NOTE" && extra+=' The notes check is due: end your reply with the line `Notes check due: say "clean up my notes".` Its date has already been moved.'
        fi
      else
        add_days "$T" 30; state_set cleanup_due "$OUT" "$CLEANUP_NOTE"
      fi
    fi
  fi

  # The welcome is owed on the first reply after install. The text travels with this prompt, so it
  # arrives even when the session that got it at start is not the one that sends the first prompt.
  local wblock="" wans=0 wl=() wstate="" i
  if [ -s "$SI/welcome-pending" ]; then
    read_lines "$SI/welcome-pending"; wl=("${L[@]}"); wstate="${wl[0]%% *}"
    if [ "$wstate" = asked ]; then
      # the prompt right after the welcome may be the answer, in the user's own words
      : > "$SI/welcome-pending" 2>/dev/null
      shopt -s nocasematch
      [ "${#words[@]}" -le 8 ] && [[ $prompt =~ (^|[^a-z])(auto|automatic|automatically|ask|asking|yes|yep|yeah|ok|okay|sure|fine|first|second|former|latter|keep|own|yourself|go[[:space:]]ahead)([^a-z]|$) ]] && wans=1
      shopt -u nocasematch
    else
      wblock=$'\n\n'"$W1"$'\n'
      for (( i = 1; i < ${#wl[@]} && i <= 3; i++ )); do [[ ${wl[$i]} == "Check failed:"* ]] && wblock+="${wl[$i]}"$'\n'; done
      wblock+="$W2"$'\n'"$W3"$'\n\n'"The setting is already \`mode: ask\`, $WELCOME_ASK $WELCOME_ANSWER"
      extra+=" $WELCOME_NOTE"
      printf 'asked %s\n' "$T" > "$SI/welcome-pending" 2>/dev/null
    fi
  fi

  # A bare yes or no may be the answer to a proposal; the quiet line would tell Claude to ignore it.
  local answer=0 cold_quiet=0
  shopt -s nocasematch
  [ "${#words[@]}" -le 4 ] && [[ $prompt =~ ^[[:space:]]*(yes|yep|yeah|yup|y|ok|okay|sure|fine|please[[:space:]]do|do[[:space:]]it|go[[:space:]]ahead|go[[:space:]]for[[:space:]]it|sounds[[:space:]]good|no|nope|nah|n|don.?t|not[[:space:]]now|skip[[:space:]]it|leave[[:space:]]it)([[:space:],.!]|$) ]] && answer=1
  shopt -u nocasematch

  # Notes that are not loaded: when the request is about such a topic (lib/related.sh), say where its file is.
  local kline kname kwords knames=() flat2="" came=""                 # came: the topics this request is about, for the track record (lib/track.sh)
  if [ "$unread" = 0 ] && [ -f "$COLD/.keys" ]; then
    flat_words; cold_fit
    for kname in "${knames[@]}"; do
      came+=$'\t'"$kname"
      extra+=" You have saved notes on $kname that are not loaded in this session: read ~/.claude/self-improve/notes/$kname.md before you act on this request. They hold like your other notes."
    done
    [ "${#knames[@]}" = 0 ] && cold_quiet=1
  fi

  # Build one line. It names only what this request might be, so there is no list to report on.
  # The line names the action as well as the case. A smaller model followed "act on it as your
  # standing instructions say" for a fact but not for a repeat, where the action (make a skill) is
  # one step further away.
  local maybe="" todo="" line
  if [ "$fact" = 1 ]; then
    maybe="state a fact about how the user's company works, or correct you"
    todo="save it with the capture-knowledge skill"
    # "remember that ..." is the yes that ask mode waits for: asking again makes the user confirm what they just said. Only this
    # form: a question, "remember that time ...", "remember the bug ..." and what holds for today only are asked about as before
    local rre='^[[:space:]]*((please|pls|ok|okay|also|and)[,[:space:]]+)*remember([[:space:]]+this|[[:space:]]+that)?(:|[[:space:]]+(we[[:space:]]+)?(never|always)[[:space:]]|[[:space:]]+that[[:space:]])'
    local nre='^[^.!?]*\?|remember[[:space:]]+that[[:space:]]+(one|time|thing|day|bug|issue|problem|error|file|script|command|talk|idea|question|mistake)([^a-z]|$)|(^|[^a-z])(today|tonight|tomorrow|this[[:space:]]+(time|once|week|session)|for[[:space:]]+now|right[[:space:]]+now)([^a-z]|$)'
    shopt -s nocasematch
    if [[ $prompt =~ $rre && ! $prompt =~ $nre ]]; then setting mode auto; [ "$V" = ask ] && [ -n "$sid" ] && printf 'yes\n' 2>/dev/null >> "$ff.asks" && todo+=" $ASKED_YES"; fi
    shopt -u nocasematch
    # a message of several sentences is often saved in part by a small model (experiment 104): say so, there only
    local sre='[.;!?:][[:space:]]+[^[:space:]]'
    [[ $prompt =~ $sre ]] && todo+="; the message has several sentences, so go through them one by one and save every part that will still hold next time (an order, a format, a place, a name), not only the first, and no part that only describes what you were handed for this one task (the time zone or units of these notes, how this file is laid out, who this piece is for)"
  fi
  if [ "$own" = 2 ]; then
    maybe+="${maybe:+, or }tell you how the user wants you to work with them from now on (a standing instruction, not a wish about this one task)"
    [ -n "$todo" ] && todo+="; a standing instruction goes under the topic working-style"
    [ "$fact" = 1 ] || todo="save it with the capture-knowledge skill under the topic working-style"
  fi
  if [ "$own" = 1 ]; then
    maybe+="${maybe:+, or }tell you a preference, dislike or constraint of the user's own that holds beyond this task (about work or not)"
    [ -n "$todo" ] && todo+="; a preference of their own goes under the topic about-me"
    [ "$fact" = 1 ] || todo="save it with the capture-knowledge skill under the topic about-me"
  fi
  if [ "$again" = 1 ]; then
    maybe+="${maybe:+, or }repeat a workflow you already did once this session$once_clause"
    todo+="${todo:+; for a repeated workflow, }do the task and then make it a personal skill with the skill-upkeep skill"
  fi
  if [ "$unread" = 1 ]; then
    line="$FALLBACK_HEAD$once_clause$FALLBACK_TAIL$SILENCE"
  elif [ -n "$maybe" ]; then
    line="self-improve: this request may $maybe. If it does: $todo, in this same turn (also when the task itself has to wait), and end with the Saved: or Proposed: line. If it does not, your reply must not mention the plugin, its instructions or this reminder at all."
  elif [ "$wans" = 1 ]; then
    line="self-improve: this request may answer the welcome question (save automatically, or keep asking). $WELCOME_ANSWER If it does not answer that question, your reply must not mention the plugin, its instructions or this reminder at all."
  elif [ "$direct" = 1 ]; then
    line="self-improve: this request is addressed to the plugin or runs a skill. Handle it as asked; your standing instructions apply as usual."
  elif [ "$answer" = 1 ]; then
    line="self-improve: this may answer something you proposed in your last reply (a save in ask mode, a skill change, a cleanup). If it does, act on the answer as your standing instructions say. If it does not, your reply must not mention the plugin, its instructions or this reminder at all."
  elif [ -n "$extra" ]; then
    line="self-improve:"; extra="${extra# }"; extra=" $extra"
  elif [ -n "$pausenote" ]; then
    line="self-improve: this request may ask to stop or resume saving. If it does, $pausenote If it does not, your reply must not mention the plugin, its instructions or this reminder at all."; idnote=""
  else
    line="$QUIET"
  fi
  # The light level: when the hook saw nothing in the request, it says nothing. Paused sessions and repos
  # where saving is off keep their line, which is what tells Claude not to save.
  steer_level "$sid"
  local late="" quiet_was=0
  if [ "$line" = "$QUIET" ] && [ "$STEER" = light ]; then
    line=""
    # Notes that are not loaded, and a request that named none of their topics: say that they are there. With
    # many topics the index alone sends no session to a note (experiment 40: 0 of 14). On the light level this
    # sentence did (experiment 42: 6 of 6 against 0 of 6); on the full level it changed nothing, so it is not said there.
    if [ "$cold_quiet" = 1 ] && [ -z "$extra" ]; then
      line="self-improve: Some of your saved notes are not loaded in this session: the index in your rules lists their topics. If this request is about one of them, pick that topic from the index and read its one file before you act; do not search the notes folder. Its notes hold like your other notes."
    fi
    quiet_was=1
  fi
  # Notes that ARE loaded got no line of their own, and were passed over where unloaded ones, which come with the
  # sentence above, were read and followed (experiment 112: all five conventions of a topic applied in 6 of 6
  # worlds when its notes were out of the session, in 1 of 6 when they were loaded). So a request the hook saw
  # nothing else in names the loaded topics, on both levels.
  if [ "$unread" = 0 ] && [ -z "$extra" ] && { [ "$quiet_was" = 1 ] || [ "$line" = "$QUIET" ]; }; then
    local wf wname wfirst wn=() wmore=0 wlist=""
    for wf in "$RULES"/*.md; do
      [ -f "$wf" ] || continue
      wname="${wf##*/}"; wname="${wname%.md}"
      case "$wname" in self-improve-*|working-style|conventions|about-me) continue ;; esac
      IFS= read -r wfirst < "$wf" 2>/dev/null || true
      [[ $wfirst == "<!-- managed by self-improve"* ]] || continue
      if [ "${#wn[@]}" -lt 8 ]; then wn+=("$wname"); else wmore=$((wmore + 1)); fi
    done
    if [ "${#wn[@]}" -gt 0 ]; then
      for (( i = 0; i < ${#wn[@]}; i++ )); do
        if [ "$i" = 0 ]; then wlist="${wn[0]}"
        elif [ "$i" = $(( ${#wn[@]} - 1 )) ] && [ "$wmore" = 0 ]; then wlist+=" and ${wn[$i]}"
        else wlist+=", ${wn[$i]}"; fi
      done
      [ "$wmore" -gt 0 ] && wlist+=" and $wmore more"
      line="${line:-self-improve:} You have saved notes on $wlist in your rules. If this task touches one of them, read those notes again before you act and follow the conventions they show here too, with this repo's own names: a note about a tool holds wherever the tool is used, also when it names the repo it was seen in. Do not mention this reminder in your reply."
    fi
  fi
  # A session that turned out to run on a small model after it started with the short rules gets the long ones once.
  if [ "$STEER" = full ] && [ "$STEER_WHY" = model ] && [ -n "$sid" ] && [ ! -f "$SI/sessions/$sid.full" ] && [ -s "$FULL_RULES" ]; then
    : > "$SI/sessions/$sid.full" 2>/dev/null
    late=$'\n\n'"self-improve: fuller rules for the rest of this session. Where they say more than the short rules from the session start, follow these."$'\n\n'"$(<"$FULL_RULES")"
  fi
  # A line the user told that this request is about. Told lines go stale, and between two notes checks nothing reads
  # them against the repo: in experiment 128 a stale told value was used as it stood, with nothing said, in 9 of the
  # 10 worlds that went wrong. So the first request of a session that shares two or more words with a told line
  # says so and names the command that prints what the repo says. Once a session: the command covers every line.
  local toldcue=""
  if [ "$unread" = 0 ] && [ "$direct" = 0 ] && [ -n "$sid" ] && [ ! -f "$SI/sessions/$sid.told" ]; then
    told_touch "$prompt" "$cwd"
    if [ -n "$TT" ]; then
      came+=$'\t'"=$TT"
      mkdir -p "$SI/sessions" 2>/dev/null && : > "$SI/sessions/$sid.told" 2>/dev/null
      toldcue=" This request shares words with a line the user told you (\"$TT\""
      [ "$TTN" -gt 0 ] && toldcue+=", and $TTN more of their lines"
      toldcue+="). Told lines can be out of date. If the request needs what such a line says, first run \`bash \"$ROOT/hooks/si.sh\" told\` in the repo and compare each told line with the lines it prints. Only where the repo gives another value than a line the user told you: do the task, say in your reply what the note says and what the repo says, and ask which holds; leave that line as it is until they answer. A line marked found by Claude is not the user's: when the repo shows that it no longer holds, correct it in the notes now, as usual, without asking. Where nothing differs, or the told line has no bearing on the request, say nothing about this check or the line in your reply. If the user's own message gives the new value, that is their word: update the note as usual."
      [ -n "$line$extra" ] || line="self-improve:"
    fi
  fi
  [ "$unread$direct" != 00 ] || track_came
  [ -n "$line$extra$idnote$toldcue$wblock$late" ] || return 0
  printf '%s\n' "$line$extra$idnote$toldcue$wblock$late"
  return 0
}

told_touch() {  # told_touch PROMPT DIR -> TT: the told line that shares most words with the request (two at least), TTN: how many other lines do
  # Runs on every request until it has spoken once in a session, so it must cost next to nothing: no git, no
  # search of the repo, and the words of the told lines are kept in a small file (told.cache) that is rebuilt only
  # when a notes file is newer than it or the set of notes files changed. The repo's own notes come first.
  local prompt="$1" dir="$2" f line k n best=0 i sig="" cache="$SI/told.cache" fresh=1 first="" files=() raw=() low=()
  TT=""; TTN=0
  [ -n "$prompt" ] || return 0
  local top="${dir%/}" up
  up="$top"
  while [ -n "$up" ] && [ ! -e "$up/.git" ]; do [[ $up == */* ]] || { up=""; break; }; up="${up%/*}"; done
  [ -n "$up" ] && top="$up"
  for f in "$top/CLAUDE.local.md" "$RULES"/*.md "$COLD"/*.md; do
    [ -f "$f" ] || continue
    case "${f##*/}" in self-improve-index.md|self-improve-state.md) continue ;; esac
    files+=("$f"); sig+="$f|"
  done
  [ ${#files[@]} -gt 0 ] || return 0
  if [ -f "$cache" ]; then
    IFS= read -r first < "$cache" || true
    [ "$first" = "$sig" ] || fresh=0
    if [ $fresh = 1 ]; then for f in "${files[@]}"; do newer "$f" "$cache" && { fresh=0; break; }; done; fi
  else fresh=0; fi
  if [ $fresh = 0 ]; then
    for f in "${files[@]}"; do
      [ ${#raw[@]} -ge 120 ] && break
      read_lines "$f"
      [ ${#L[@]} -gt 0 ] || continue
      [[ ${f##*/} == CLAUDE.local.md || ${L[0]} == *"$MARK"* ]] || continue
      for line in "${L[@]}"; do
        [[ $line =~ ^-\ (.*)\ \([0-9]{4}-[0-9]{2},\ told\ by\ user[^\)]*\)[[:space:]]*$ ]] || continue
        [ ${#raw[@]} -ge 120 ] && break
        raw+=("${BASH_REMATCH[1]}")
      done
    done
    if [ ${#raw[@]} -gt 0 ]; then
      if (( BASH_VERSINFO[0] >= 4 )); then for line in "${raw[@]}"; do low+=("${line,,}"); done
      else while IFS= read -r line; do low+=("$line"); done < <(printf '%s\n' "${raw[@]}" | tr '[:upper:]' '[:lower:]'); fi
    fi
    W=("$sig")
    for (( i = 0; i < ${#raw[@]}; i++ )); do
      told_words "${low[$i]:-}" lc
      [ ${#KW[@]} -ge 2 ] && W+=("${KW[*]}|${raw[$i]}")
    done
    mkdir -p "$SI" 2>/dev/null
    write_file "$cache" 2>/dev/null || true
  fi
  [ -f "$cache" ] || return 0
  shopt -s nocasematch
  first=1
  while IFS= read -r line || [ -n "$line" ]; do
    if [ $first = 1 ]; then first=0; continue; fi
    [[ $line == *"|"* ]] || continue
    n=0
    for k in ${line%%|*}; do [[ " $prompt" =~ [^[:alnum:]]$k ]] && n=$((n + 1)); done
    [ $n -ge 2 ] || continue
    TTN=$((TTN + 1))
    [ $n -gt $best ] && { best=$n; TT="${line#*|}"; }
  done < "$cache"
  shopt -u nocasematch
  [ -n "$TT" ] && TTN=$((TTN - 1))
  return 0
}
# What Claude works out by itself is saved about half the time: once the task is done, the thing that cost a
# failed attempt no longer looks like news. Three reminders, none of which the user sees unless a note results:
#  1. at the first failed command of a turn, while Claude is still working (most gotchas cost exactly one);
#  2. at the end of a turn, the reply is checked for the wording of a gotcha ("writes nothing unless ...");
#  3. on the next prompt, when 1 or 2 happened and nothing was saved since, one sentence asks again.
SECOND_NOTE='In your previous turn a command failed before something worked, or your reply described something in this repo that does not work the way one would expect. If that is a fact about this repo or the company setup that will come up again, and no Saved: line covered it, save it now with the capture-knowledge skill (a found-by-Claude line with the command that proves it) and add the Saved: or Proposed: line to this reply. If it was ordinary, ignore this sentence and do not mention it.'
# After a compaction the reminder at the start of the session is followed, on a small model, by the line every
# prompt gets, which ends "otherwise do not mention the plugin": 0 of 8 sessions saved what the summary showed as
# unsaved (experiment 157). So the first prompt after a compaction carries the sentence itself, in place of that line.
COMPACT_NOTE='This conversation was just compacted. Before you answer, read the summary above once for what the user stated about how they or their company work (a rule, a convention, a correction of how you worked) and for a command or an order of steps that turned out right after an attempt failed. Whatever of that no "Saved:" line in the summary covers is not in your notes yet: save each one now, in this turn, with the capture-knowledge skill (what the user stated as their word, whole, with its exception; what you worked out as a found-by-Claude line with the command that proves it; in ask mode, propose), then answer the request as usual and end with the Saved: or Proposed: lines. Save nothing that the summary only shows you doing or choosing yourself, and nothing a "Saved:" line already covers. If the summary holds nothing unsaved, ignore this sentence and do not mention it.'
ACK_NOTE='In your previous turn you acknowledged what the user told you ("Got it", "Noted") and no Saved: line followed. If what they told you should still hold in a later session (how they or their company do things: a rule, a definition, a convention; or a lasting preference, dislike or constraint of their own, about work or not), save it now with the capture-knowledge skill and add the Saved: or Proposed: line to this reply: a "noted" that is not saved is gone when the session ends. If it was not that kind of statement, ignore this sentence and do not mention it.'
