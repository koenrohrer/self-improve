import subprocess,sys
from pathlib import Path
subprocess.run(["patch","-p1","-s","--no-backup-if-mismatch","-d",sys.argv[1],"-i",str(Path(__file__).resolve().with_name("plugin.patch"))],check=True)

# the patterns compare bytes and not characters: a tenth of the time with a newer bash, the same answers; the curly apostrophe is made a plain one first, since three bytes are not one "."
p=Path(sys.argv[1])/"hooks/lib/prompt.sh"; t=p.read_text(encoding="utf-8")
for a,b in (("""  jfield prompt; prompt="$V"\n""","""  local LC_ALL=C      # bytes, not characters: for 40,000 letters the patterns below take 0.1 s instead of 4 on Linux, 1 instead of 4 in Git Bash\n  jfield prompt; prompt="$V"\n"""),
            ("""  # line ("nfrom now on"). sed,""","""  # line ("nfrom now on"). A curly apostrophe is three bytes and the patterns want one. sed,"""),
            ("""  if [[ $prompt == *'\\n'* ]]; then\n""","""  if [[ $prompt == *'\\n'* || $prompt == *’* ]]; then\n"""),
            ("""sed 's/\\\\n/\\\\n /g' 2>""","""sed 's/\\\\n/\\\\n /g; s/’/'"'"'/g' 2>""")):
    assert t.count(a)==1,(t.count(a),a); t=t.replace(a,b)
p.write_text(t,encoding="utf-8")
