"""Experiment 206: the whole input is read, whatever letters are in it. python3 E206-probe.py <plugin of r> <plugin of v>, with SEED. Made-up secrets and texts; prints counts and times only, never a value."""
import json, os, random, re, statistics, string, subprocess, sys, tempfile, time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
BASH = "/bin/bash" if os.name != "nt" else r"C:\Program Files\Git\bin\bash.exe"
ARMS = {"r": Path(sys.argv[1]).resolve(), "v": Path(sys.argv[2]).resolve()}; rnd = random.Random(int(os.environ.get("SEED", "1"))); M = int(os.environ.get("M", "240"))
UTF = "en_US.UTF-8" if sys.platform == "darwin" else "C.UTF-8"; LOC = {"UTF-8": UTF, "C": "C"}      # what a terminal sets, and a language in which a letter is a byte
AN = string.ascii_letters + string.digits; run_of = lambda n, a=AN: "".join(rnd.choice(a) for _ in range(n))
SECRET = [lambda: "gh" + "p_" + run_of(36), lambda: "AK" + "IA" + run_of(16, string.ascii_uppercase + string.digits), lambda: "password: " + run_of(14) + "7x", lambda: "sk-" + "ant-api03-" + run_of(60), lambda: "xox" + "b-" + run_of(12, string.digits) + "-" + run_of(24)]
FAR = ["ü", "ß", "é", "–", "…", "„", "“", "µ", "→", "🎉", "漢", "Ж"]; WORD = "the build runs on friday and needs a clean folder before the tests start again with deploy notes for staging".split()
def text(n, far):      # about n characters of note lines, far of them not ASCII; the first of these early on
    s = ""
    while len(s) < n: s += "- " + " ".join(rnd.choice(WORD) for _ in range(rnd.randint(4, 14))) + rnd.choice(["\n", "\n", " (2026-12, told by user)\n"])
    s = list(s[:n])
    for k in range(far): s[rnd.randrange(2, min(n, 900) if k == 0 else n)] = rnd.choice(FAR)
    return "".join(s)
def call(arm, script, args, data, loc, home, extra=None):
    env = {k: v for k, v in os.environ.items() if not k.startswith("LC_") and k != "LANG"}; env.update({"LANG": LOC[loc], "HOME": home, "USERPROFILE": home, "CLAUDE_PLUGIN_ROOT": ARMS[arm].as_posix(), **(extra or {})})
    try: p = subprocess.run([BASH, (ARMS[arm] / "hooks" / script).as_posix(), *args], input=data.encode("utf-8"), capture_output=True, env=env, timeout=40)
    except subprocess.TimeoutExpired: return "late"
    return p.stdout.decode("utf-8", "replace")
def many(f, jobs):
    with ThreadPoolExecutor(3) as ex: return list(ex.map(lambda j: f(*j), jobs))
Q = lambda o: json.dumps(o, ensure_ascii=False)
def event(tool, t): return Q({"session_id": "s", "tool_name": tool, "tool_input": {"command": "cat >> ~/.claude/rules/a.md <<'EOF'\n" + t + "\nEOF"} if tool == "Bash" else {"file_path": "/home/kr/.claude/rules/a.md", **({"content": t} if tool == "Write" else {"old_string": "- a", "new_string": t})}})

# 1. writes to the notes, half of them with a made-up secret: is it refused?
size = lambda: rnd.choice([rnd.randint(150, 900), rnd.randint(900, 1100), rnd.randint(1100, 4000), rnd.randint(4000, 30000)]); rows = []
for i in range(M):
    n = size(); far = rnd.choice([0, 1, 1, 3, 30]); t = text(n, far); s = i % 2 == 0
    if s: lines = t.split("\n"); lines.insert(rnd.randint(len(lines) // 2, len(lines)), "- it is " + rnd.choice(SECRET)()); t = "\n".join(lines)
    rows.append((s, far > 0, len(t.encode()) > 850, event(rnd.choice(["Write", "Write", "Edit", "Bash"]), t)))
with tempfile.TemporaryDirectory() as h:
    got = {(a, l): [x if x == "late" else '"deny"' in x for x in many(call, [(a, "secret-guard.sh", [], r[3], l, h) for r in rows])] for a in ARMS for l in LOC}
    S = [i for i, r in enumerate(rows) if r[0]]; hole = [i for i in S if rows[i][1] and rows[i][2]]
    print(json.dumps({"part": "guard", "writes": len(rows), "with a secret": len(S), "long, with a far letter": len(hole), "secret let through": {f"{a} {l}": sum(g[i] is not True for i in S) for (a, l), g in got.items()},
        "of the long ones with a far letter": {f"{a} {l}": sum(g[i] is not True for i in hole) for (a, l), g in got.items()}, "clean ones refused": {f"{a} {l}": sum(g[i] is not False for i, r in enumerate(rows) if not r[0]) for (a, l), g in got.items()},
        "v: same answer in both languages": sum(x == y for x, y in zip(got["v", "UTF-8"], got["v", "C"]))}), flush=True)

    # 2. every length around the first read, with a letter of two to four bytes at every place around it: does the end arrive?
    jobs = []
    for n in range(1000, 1042, 2):
        for ch in ("", "ü", "–", "🎉"):
            e = event("Write", ""); head = e[:e.index('"content": "') + 12]; at = 1024 - len(head) - rnd.randint(0, 5); body = "a" * at + ch + "b" * (n - at - len(head)) + "END"; jobs.append(head + body + '"}}')
    out = {a: many(call, [(a, "secret-guard.sh", ["--parse"], j, "UTF-8", h) for j in jobs]) for a in ARMS}
    whole = lambda o, j: json.loads(j)["tool_input"]["content"] in o
    print(json.dumps({"part": "edge", "inputs": len(jobs), "whole text arrived": {a: sum(map(whole, o, jobs)) for a, o in out.items()}}), flush=True)

# 3. long requests with a rule at their end: is it noticed, as in the other language?
def ask(a, p, l):
    with tempfile.TemporaryDirectory() as d: return "this request may" in call(a, "si.sh", ["prompt"], Q({"session_id": "s", "cwd": d, "prompt": p}), l, d)
P = [text(rnd.randint(1100, 4000), 4).replace("(2026-12, told by user)", "").replace("- ", "") + "\nfrom now on we use " + rnd.choice(["pnpm", "yarn", "make", "podman"]) + " for " + rnd.choice(["builds", "releases", "tests"]) + " at work" for _ in range(M // 6)]
seen = {(a, l): many(ask, [(a, p, l) for p in P]) for a in ARMS for l in LOC}
print(json.dumps({"part": "requests", "long, with a rule at the end": len(P), "noticed": {f"{a} {l}": sum(x) for (a, l), x in seen.items()}, "v: same in both languages": sum(x == y for x, y in zip(seen["v", "UTF-8"], seen["v", "C"]))}), flush=True)

# 4. company notes: shown whole or named, never cut without a word
def team(a, t, l):
    with tempfile.TemporaryDirectory() as d:
        c = Path(d) / "team"; c.mkdir(); (c / "a.md").write_bytes(t.encode("utf-8")); s = Path(d) / ".claude/self-improve"; s.mkdir(parents=True); (Path(d) / ".claude/rules").mkdir(); (s / "settings.md").write_text(f"- company_notes: {c.as_posix()}\n", encoding="utf-8")
        o = call(a, "si.sh", ["rules"], Q({"session_id": "s", "cwd": d, "source": "startup"}), l, d) + call(a, "si.sh", ["session-start"], Q({"session_id": "s", "cwd": d, "source": "startup"}), l, d)
    return "whole" if t.strip() in o else "named" if "not shown here: a.md" in o else "cut" if t[:200] in o else "nothing"
N = [text(n, far).strip() + " END" for n in (400, 1500, 2700, 2900, 2990, 3100, 5000, 13000) for far in (0, 5, 300)]
kinds = {a: many(team, [(a, t, "UTF-8") for t in N]) for a in ARMS}; print(json.dumps({"part": "company notes", "notes": len(N), "up to 3000 characters": sum(len(t) <= 3000 for t in N), **{a: {k: o.count(k) for k in ("whole", "named", "cut", "nothing")} for a, o in kinds.items()}}), flush=True)

# 5. time
T = {}
with tempfile.TemporaryDirectory() as h:
    for name, (script, args, d) in {"guard, 300 bytes": ("secret-guard.sh", [], event("Write", text(300, 0))), "guard, 900 bytes": ("secret-guard.sh", [], event("Write", text(780, 0))), "guard, 4 KB": ("secret-guard.sh", [], event("Write", text(4000, 0))), "guard, 4 KB with far letters": ("secret-guard.sh", [], event("Write", text(4000, 9))), "request": ("si.sh", ["prompt"], Q({"session_id": "s", "cwd": h, "prompt": "run the tests"})), "long request": ("si.sh", ["prompt"], Q({"session_id": "s", "cwd": h, "prompt": text(4000, 0)}))}.items():
        took = {a: [] for a in ARMS}
        for i in range(25):
            for a in (("r", "v") if i % 2 else ("v", "r")): t0 = time.time(); call(a, script, args, d, "UTF-8", h); took[a].append(time.time() - t0)
        T[name] = {a: round(1000 * statistics.median(x), 1) for a, x in took.items()}
print(json.dumps({"part": "ms", **T}), flush=True)
