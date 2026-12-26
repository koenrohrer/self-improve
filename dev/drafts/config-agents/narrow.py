import sys; from pathlib import Path
p=Path(sys.argv[1])/"plugin/hooks/lib/note.sh"; t=p.read_text(); a='! [ "$d/$s" -ef "$H/.claude/CLAUDE.md" ] &&'; assert t.count(a)==1
p.write_text(t.replace(a,'{ [ "$d" = "$1" ] || ! [ "$d/$s" -ef "$H/.claude/CLAUDE.md" ]; } &&'))
