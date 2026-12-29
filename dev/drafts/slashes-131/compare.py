"""compare.py OLD-HOOKS NEW-HOOKS [N] [SEED]: row 131, for the bash guard. The folders are plugin/hooks of two versions. N texts are put together from pieces that lie close to the guard's patterns: names of folders in any capitals, runs of
slashes and backslashes, quotes, blanks, stars, letters outside ASCII. in_scope of both guards says of each whether it is looked at, with and without CLAUDE_CONFIG_DIR. Ends with 1 when one answer differs."""
import collections, json, os, random, subprocess, sys, tempfile, time
from pathlib import Path
OLD, NEW = (Path(x).resolve() for x in sys.argv[1:3]); N = int(sys.argv[3]) if len(sys.argv) > 3 else 20000; SEED = int(sys.argv[4]) if len(sys.argv) > 4 else 131; R = random.Random(SEED)
BASH = os.environ.get("TEST_BASH", r"C:\Program Files\Git\bin\bash.exe") if os.name == "nt" else "/bin/bash"
FOLDER = ".claude", ".claude", ".Claude", ".CLAUDE", "work", "Work", ".claude.claude", ".claud", "workspace", "$CLAUDE_CONFIG_DIR"; INSIDE = "projects", "projects", "Projects", "rules", "skills", "memory", "memory", "MEMORY", "self-improve", "-home-kr-p", "p", "x.md", "*"
SIGNS = " ", " ", "; ", "/", "/", "/", "//", "\\", "\\\\", "'", '"', "\n", "\t", ".", "./", "-", "~/", "cd ", "echo x >> ", "$d/", "*", "[a]", "?", "(", ")", "é", "工", "word ", "&& "
def text():
    x = []
    for _ in range(R.randint(3, 22)): k = R.random(); s = R.choice(FOLDER if k < .2 else INSIDE if k < .5 else SIGNS); x.append(s * R.randint(2, 40) if s in "/\\" and R.random() < .2 else s)
    if R.random() < .5: x.insert(0, R.choice(("cd ~/.claude", "cd ~/.claude/projects", "cd /home/kr/work", "cd ~/'work'/projects", "x/.claude/projects/p")) + R.choice(("/" * R.randint(0, 9), ";", " ", "\\" * R.randint(1, 5))))
    return "".join(x)
texts = [text() for _ in range(N)]; data = "".join(json.dumps(x, ensure_ascii=False) + "\n" for x in texts).encode()
def ask(hooks, conf):
    with tempfile.TemporaryDirectory() as d:
        src = (hooks / "secret-guard.sh").read_text(encoding="utf-8"); g = Path(d) / "g.sh"; g.write_bytes((src[:src.index('if [ "${1:-}" = "--parse" ]')] + '\nwhile IFS= read -r l; do if in_scope "$l" any; then printf 1; else printf 0; fi; done\n').encode())
        env = {k: v for k, v in os.environ.items() if k != "CLAUDE_CONFIG_DIR"}; env.update({"CLAUDE_CONFIG_DIR": conf} if conf else {}); t = time.time(); p = subprocess.run([BASH, g.as_posix()], input=data, env=env, capture_output=True); assert not p.stderr, p.stderr[:500]
    assert len(p.stdout) == N, (len(p.stdout), N); return p.stdout.decode(), time.time() - t
bad = 0
for conf in "", "/home/kr/work":
    (o, a), (n, b) = ask(OLD, conf), ask(NEW, conf); other = [i for i in range(N) if o[i] != n[i]]; bad += len(other)
    print(f"seed {SEED}, {N} texts, {'with the variable' if conf else 'without the variable'}: {o.count('1')} looked at before, {n.count('1')} now, {len(other)} with another answer; {a:.1f} s before, {b:.1f} s now", *(repr(texts[i]) for i in other[:6]), sep="\n   ")
sys.exit(bool(bad))
