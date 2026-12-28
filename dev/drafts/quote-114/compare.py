"""compare.py OLD-GUARD NEW-GUARD [N] [SEED]: row 114. N made-up commands, each written plainly and with quotes closed early, through the part of both guards that decides whether a command is looked at (in_scope).
Ends with 1 when a command that OLD looks at is passed over by NEW, when NEW answers otherwise for a command without such a quote, when one with a quote is passed over though its plain form is looked at. Told only: one that is newly looked at though its plain form is not."""
import collections, json, os, random, subprocess, sys, tempfile
from pathlib import Path
OLD, NEW = (Path(x).resolve() for x in sys.argv[1:3]); N = int(sys.argv[3]) if len(sys.argv) > 3 else 4000; R = random.Random(int(sys.argv[4]) if len(sys.argv) > 4 else 114)
BASH = os.environ.get("TEST_BASH", r"C:\Program Files\Git\bin\bash.exe") if os.name == "nt" else "/bin/bash"
HOMES = "/home/kr/", "$HOME/", "~/", "", "/srv/app/"; DOT = ".claude", ".claude", ".claude", ".claudette", "claude"; SUB = "projects", "projects", "projects", "projects-old", "plugins", "rules", "my-projects", "projects/p"
FIRST = "cd {} && ", "cd {}; ", "ls {} && ", "pushd {} >/dev/null; ", "(cd {} && ls); ", "D={}; cd $D; ", "cat {}/x.json | jq . ; "
THEN = ("echo KEY >> p/memory/MEMORY.md", "echo KEY >> */memory/a.md", 'echo KEY >> "$P"/memory/MEMORY.md', "echo KEY >> memory/MEMORY.md", "echo KEY >> memoryless/x", "KEY pytest src/memory/", "KEY pytest src/tests/", "KEY ./run.sh", "cd ~/proj && KEY pytest rules/",
        "echo KEY >> rules/x.md", "git commit -m 'KEY projects/memory'", "cd ~/projects/app; KEY pytest src/memory/", "cat p/notes.md", "echo KEY > p/src/x.md")
def paths():      # the same path plainly, and with a quote that ends or begins between two of its folders
    h, d, s = R.choice(HOMES), R.choice(DOT), R.choice(SUB); q = R.choice("'\"")
    return h + d + "/" + s, R.choice((q + h + d + q + "/" + s, h + q + d + q + "/" + s, q + h + d + "/" + q + s, q + h + d + q + "/" + q + s + q, h + d + "/" + q + s + q))
rows = []
for _ in range(N):
    a, b = paths(); f, t = R.choice(FIRST), R.choice(THEN); rows.append((f.format(a) + t, f.format(b) + t))
def ask(guard, texts):
    with tempfile.TemporaryDirectory() as d:
        src = guard.read_text(encoding="utf-8"); cut = src.index('if [ "${1:-}" = "--parse" ]'); g = Path(d) / "g.sh"; g.write_bytes((src[:cut] + '\nwhile IFS= read -r l; do if in_scope "$l" Bash; then echo 1; else echo 0; fi; done\n').encode())
        env = {k: v for k, v in os.environ.items() if k != "CLAUDE_CONFIG_DIR"}
        out = subprocess.run([BASH, g.as_posix()], input="".join(json.dumps("/home/kr/proj\n" + x)[1:-1] + "\n" for x in texts).encode(), capture_output=True, env=env).stdout.decode().split()
    assert len(out) == len(texts), (len(out), len(texts)); return [x == "1" for x in out]
plain, quoted = zip(*rows); op, oq, np, nq = ask(OLD, plain), ask(OLD, quoted), ask(NEW, plain), ask(NEW, quoted)
c = collections.Counter(); show = collections.defaultdict(list)
for i in range(N):
    for name, bad, text in (("looked at before, passed over now", (op[i] and not np[i]) or (oq[i] and not nq[i]), quoted[i]), ("without such a quote, another answer", op[i] != np[i], plain[i]), ("the plain path is looked at, the one with a quote is not", op[i] and not nq[i], quoted[i]), ("newly looked at, and the plain path is not", nq[i] and not oq[i] and not op[i], quoted[i])):
        c[name] += bad; bad and len(show[name]) < 6 and show[name].append(text)
    c["newly looked at"] += nq[i] and not oq[i]
print(f"{N} commands, plain ones looked at {sum(op)}, with a quote {sum(oq)} before and {sum(nq)} now |", dict(c))
for k, v in show.items(): print(k, *v, sep="\n   ")
sys.exit(bool(sum(v for k, v in c.items() if not k.startswith("newly"))))
