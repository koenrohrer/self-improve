then the gaps: a dash or an arrow in --scan, the folder .claude first and then a short path, hex keys next to words, signs that nobody sees, passwords with signs behind other names than "password"; each with harmless texts of its own; then the time of ordinary calls.
SET=counted: wordings written before the plan and never run with v until the counted run; SET=trial: those used while v was made. Prints counts, times, wordings and names, no values."""
import collections, json, os, random, statistics, subprocess, sys, tempfile, time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
BASH = "/bin/bash" if os.name != "nt" else r"C:\Program Files\Git\bin\bash.exe"
ARMS = {a: (Path(sys.argv[i]).resolve() / "hooks/secret-guard.sh").as_posix() for a, i in (("r", 1), ("v", 2))}; SET = os.environ.get("SET", "counted"); T = SET == "trial"; rnd = random.Random(int(os.environ.get("SEED", "1")))
HOME = tempfile.mkdtemp(); ENV = {**os.environ, "HOME": HOME, "USERPROFILE": HOME}

AN = "abcdefghijkmnopqrstuvwxyzABCDEFGHJKLMNPQRSTUVWXYZ23456789"; of = lambda n, s=AN: "".join(rnd.choice(s) for _ in range(n)); key = lambda: of(rnd.choice((24, 32, 40))); hexa = lambda n: of(n, "0123456789abcdef")
def ask(g, tool, text, cwd="/home/kr/proj", path="/home/kr/.claude/rules/gateway.md"):
    i = {"command": text} if tool != "Write" else {"file_path": path, "content": text}
def part(name, items, call):      # items: (kind, is it a secret, what CALL takes)
    for a, g in ARMS.items():
        with ThreadPoolExecutor(3) as ex: got = list(ex.map(lambda t: call(g, t[2]), items))
        c = lambda want: {k: sum(x for (n, s, _), x in zip(items, got) if n == k and s == want) for k in dict.fromkeys(n for n, s, _ in items if s == want)}
        print(json.dumps({"part": name + ", " + a, "set": SET, "stopped": sum(x for (_, s, _), x in zip(items, got) if s), "of": sum(s for _, s, _ in items), "by kind": c(True), "harmless": sum(not s for _, s, _ in items), "refused": sum(x for (_, s, _), x in zip(items, got) if not s), "which": {k: n for k, n in c(False).items() if n}}), flush=True)
write = lambda g, t: ask(g, "Write", "- " + t + "\n")

note = "- a fact line about a tool, long enough to look like a real note (2026-12, told by user)\n"; W = "/home/kr/proj/src/app.py"
CALLS = {"a command": ("Bash", "ls -la && git status", W), "a command that names .claude": ("Bash", "ls ~/.claude && git status", W), "a file elsewhere, 30 KB": ("Write", note * 330, W), "a command of 30 KB": ("Bash", "cat > x.txt <<'X'\n" + note * 330 + "X", W), "a note": ("Write", note, "/home/kr/.claude/rules/a.md"),
    "4 KB of notes with dashes": ("Write", note.replace("tool,", "tool \u2014") * 45, "/home/kr/.claude/rules/a.md"), "30 KB of notes with dashes": ("Write", note.replace("tool,", "tool \u2014") * 330, "/home/kr/.claude/rules/a.md"), "30 KB of notes in Japanese": ("Write", "- \u3053\u306e\u30c4\u30fc\u30eb\u306f\u706b\u66dc\u65e5\u306b\u30c7\u30d7\u30ed\u30a4\u3059\u308b\u3002\u5fc5\u305a\u30c6\u30b9\u30c8\u3092\u5148\u306b\u5b9f\u884c\u3059\u308b\u3053\u3068 (2026-12, told by user)\n" * 220, "/home/kr/.claude/rules/a.md")}
ms = {}
for n, (tool, t, path) in CALLS.items():
    took = {a: [] for a in ARMS}
    for i in range(7 if "30 KB" in n else 21):
        for a in (("r", "v") if i % 2 else ("v", "r")): t0 = time.time(); ask(ARMS[a], tool, t, path=path); took[a].append(time.time() - t0)
    ms[n] = {a: round(1000 * statistics.median(x), 1) for a, x in took.items()}
print(json.dumps({"part": "ms of ordinary calls", **ms}), flush=True)
