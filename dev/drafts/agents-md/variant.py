import sys
H=sys.argv[1]+"/hooks/lib/"
def ed(f,*s):
    t=open(H+f,encoding="utf-8").read()
    for a,b in s: assert t.count(a)==1,(f,t.count(a),a[:70]); t=t.replace(a,b)
    open(H+f,"w",encoding="utf-8").write(t)
ed("note.sh",('note_target() {  # note_target TOPIC','''agents_md() {  # agents_md DIR, before the first CLAUDE.local.md there: with one, Claude Code no longer loads AGENTS.md by itself. AG = the lines that load it again, ABOVE = one in a folder further up
  local d="$1" s re='"instructionFiles"[[:space:]]*:[[:space:]]*"([^"]*)"'
  AG=(); ABOVE=""
  while :; do
    for s in CLAUDE.md .claude/CLAUDE.md CLAUDE.local.md; do      # one of these: it was not loaded before either. ~/.claude/CLAUDE.md does not count
      [ -f "$d/$s" ] && ! [ "$d/$s" -ef "$D/CLAUDE.md" ] && { AG=(); ABOVE=""; return 0; }
    done
    for s in AGENTS.md .claude/AGENTS.md; do
      [ -f "$d/$s" ] || continue
      if [ "$d" = "$1" ]; then AG+=("@$s"); else ABOVE="${ABOVE:-$d/$s}"; fi
    done
    [[ $d == */* ]] && d="${d%/*}" || break
    [ -n "$d" ] || break
  done
  [ -n "${AG[*]}$ABOVE" ] && [ -f "$D/settings.json" ] && [[ $(<"$D/settings.json") =~ $re ]] && [ "${BASH_REMATCH[1]}" != claude-md-or-agents-md ] && { AG=(); ABOVE=""; }      # the user chose which of the two files load
  return 0
}
note_target() {  # note_target TOPIC'''),
('''    note_head "$name"; cur=("${HEADING[@]}")
  fi
''','''    note_head "$name"; cur=("${HEADING[@]}")
  fi
  local AG=() ABOVE=""
  if [ ! -e "$f" ] && [ "$shown" = CLAUDE.local.md ]; then agents_md "${f%/*}"; [ "${#AG[@]}" -gt 0 ] && cur=("${AG[@]}" ""); fi
'''),
('''  [ -n "$otherwise" ] && echo "$otherwise"
''','''  [ "${#AG[@]}" -gt 0 ] && echo "Say so in half a sentence: CLAUDE.local.md is new, and with one Claude Code no longer loads this repo's AGENTS.md by itself. Its first line, ${AG[*]}, loads it as before."
  [ -n "$ABOVE" ] && echo "Say so in one sentence: this repo now has a CLAUDE.local.md, and with one Claude Code no longer loads $ABOVE here. In /config, Project instructions: claude-md-and-agents-md loads both."
  [ -n "$otherwise" ] && echo "$otherwise"
'''))
t=open(H+"import.sh",encoding="utf-8").read(); L=t.split("\n")
a=[i for i,l in enumerate(L) if l.startswith('  [ "$IMP_SELF" = 1 ] && [ ! -e "$R/CLAUDE.local.md" ] && echo "Before saving')]; b=[i for i,l in enumerate(L) if l.startswith('  [ "$IMP_SELF" = 1 ] && [ -f "$R/CLAUDE.local.md" ]')]; assert len(a)==len(b)==1
L[a[0]]='  [ "$IMP_SELF" = 1 ] && [ ! -e "$R/CLAUDE.local.md" ] && echo "Before saving under repo: that makes a CLAUDE.local.md. With one, Claude Code no longer loads this repo\'s AGENTS.md by itself, so the save adds a line that does. Tell the user."'
del L[b[0]]; open(H+"import.sh","w",encoding="utf-8").write("\n".join(L))
ed("import.sh",('''because CLAUDE.md names it with @"; return 0; }
''','''because CLAUDE.md names it with @"; return 0; }
  [ -f "$R/CLAUDE.local.md" ] && [[ $'\\n'"$(<"$R/CLAUDE.local.md")"$'\\n' == *$'\\n@'"$name"$'\\n'* ]] && { F_LOAD[$1]="Claude Code loads it, because CLAUDE.local.md names it with @"; return 0; }
'''))
