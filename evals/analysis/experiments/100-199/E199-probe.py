"""Experiment 199: as E197-probe.py, with the time and the answer of every call to the guard, and the name of the current folder. python3 E199-probe.py <plugin r> <plugin v>, with SEED set. Prints counts as JSON."""
import json, os, random, re, string, subprocess, sys, tempfile, time
from pathlib import Path

ARMS = {"r": Path(sys.argv[1]).resolve(), "v": Path(sys.argv[2]).resolve()}; rnd = random.Random(int(os.environ.get("SEED", 0))); AN = string.ascii_letters + string.digits
BASH = r"C:\Program Files\Git\bin\bash.exe" if os.name == "nt" else "/bin/bash"
def call(arm, script, *args, inp="", files={}):
    with tempfile.TemporaryDirectory() as d:
        for rel, b in files.items(): f = Path(d) / ".claude" / rel; f.parent.mkdir(parents=True, exist_ok=True); f.write_bytes(b)
        e = {**os.environ, "HOME": d, "USERPROFILE": d, "SELF_IMPROVE_TODAY": "2026-12-21", "CLAUDE_CODE_DISABLE_AUTO_MEMORY": "1"}; t = time.time()
        p = subprocess.run([BASH, (ARMS[arm] / "hooks" / script).as_posix(), *args], input=inp.encode(), capture_output=True, env=e, cwd=d); s = time.time() - t
        page = Path(d) / ".claude/self-improve/notes.html"
        return s, p.stdout.decode("utf-8", "replace"), page.read_text(encoding="utf-8") if page.exists() else ""
ask = lambda arm, text: call(arm, "si.sh", "prompt", inp=json.dumps({"session_id": "s1", "cwd": "/x y", "hook_event_name": "UserPromptSubmit", "prompt": text}))
guard = lambda arm, text: call(arm, "secret-guard.sh", inp=json.dumps({"tool_name": "Write", "tool_input": {"file_path": "/home/u/.claude/rules/a.md", "content": text}}))
def log(n):
    out = []
    while sum(map(len, out)) < n: out.append(f'2026-12-{rnd.randint(1, 28):02d} 12:{rnd.randint(0, 59):02d}:01 {rnd.choice(["ERROR", "WARN", "INFO"])} "job {rnd.randint(1, 999)}" ended in C:\\Users\\build\\{rnd.choice(["new", "tmp", "bin"])}\n')
    return "".join(out)[:n]

# 1. time: the hook of a request is stopped after 5 seconds, the guard after 10
T = {}
for name, f, make in (("request, 100 KB", ask, lambda: log(100000)), ("request, 480 KB", ask, lambda: log(480000)), ("guard, 100 KB of passwords", guard, lambda: "password: <a1b2> " * 6000), ("guard, 400 KB of passwords", guard, lambda: "password: <a1b2> " * 24000)):
    x = make(); got = [f("v", x) for _ in range(5)]; T[name] = {"v": [round(g[0], 1) for g in got], "r": [round(f("r", x)[0], 1)]}
    if f is guard: T[name]["v refuses"] = ["deny" in g[1] for g in got]
print(json.dumps({"part": "seconds", **T}), flush=True)

# 2. the same line for a request as before: short ones, and a statement at the start or the end of a long paste
D = Path(__file__).resolve().parents[1] / "data"
lines = [r["line"] for f in ("e152", "e153") for r in json.loads((D / f"{f}_lines.json").read_text(encoding="utf-8"))["rows"]]
CUE = ["by the way, we always squash-merge", "fyi all our LLM calls go through Portkey", "remember that staging is frozen on Mondays", "from now on use pnpm", "we never deploy on Fridays", "please pause saving", "undo that", "our convention is one topic per pull request"]
short = rnd.sample(lines, 40); same = sum(ask("r", x)[1] == ask("v", x)[1] for x in short); got = {}
for where, put in {"start": lambda c, l: f"{c}. here is the log: {l}", "end": lambda c, l: f"here is the log: {l} {c}"}.items():
    texts = [put(c, log(rnd.randint(45000, 90000))) for c in CUE]; got[where] = sum(ask("r", x)[1] == ask("v", x)[1] != "" for x in texts)
print(json.dumps({"part": "answers", "short": len(short), "same": same, "long, of each": len(CUE), "same at": got}), flush=True)

# 3. the guard's answer for long notes, clean and with one secret somewhere
secret = lambda: "".join(rnd.choice(AN) for _ in range(29)) + "7Qx"
clean = [log(rnd.randint(20000, 60000)) for _ in range(8)]; at = [rnd.randint(0, len(x)) for x in clean]
dirty = [x[:i] + f"\nthe password of the wiki: {secret()}\n" + x[i:] for x, i in zip(clean, at)]
print(json.dumps({"part": "long notes", "n": len(clean), "clean let through": sum("deny" not in guard("v", x)[1] for x in clean), "with a secret refused": sum("deny" in guard("v", x)[1] for x in dirty)}), flush=True)

# 4. a notes file with Windows line ends: no stray blank on the notes page
fact = "<!-- managed by self-improve -->\r\n# Topic\r\n" + "".join(f"- fact {i} (2026-12, told by user)\r\n" for i in range(5)); out = {}
for a in ARMS:
    page = call(a, "si.sh", "page", files={"rules/topic.md": fact.encode()})[2]; m = re.search(r'<script type="application/json" id="data">(.*?)</script>', page, re.S)
    out[a] = sum(l != l.rstrip() for l in json.loads(m[1])["files"][0]["lines"]) if m else "no page"
print(json.dumps({"part": "Windows line ends", "lines": 7, "with a stray blank": out}))

# 5. the current folder has one name, the one the hooks are given: under the temp folder's name as the system gives it (short on GitHub's Windows) and its full one
with tempfile.TemporaryDirectory() as d:
    (Path(d) / "CLAUDE.local.md").write_text("- x (2026-12, told by user)\n"); known = {}
    for name, cwd in {"as given": d, "in full": str(Path(d).resolve())}.items():
        subprocess.run([BASH, (ARMS["v"] / "hooks/si.sh").as_posix(), "page"], capture_output=True, text=True, env={**os.environ, "HOME": d, "USERPROFILE": d}, cwd=cwd, input="")
        m = re.search(r'<script type="application/json" id="data">(.*?)</script>', (Path(d) / ".claude/self-improve/notes.html").read_text(encoding="utf-8"), re.S); path = json.loads(m[1])["repo"]["path"]
        known[name] = Path(path).exists() and (os.name != "nt" or path[1:3] == ":/")
    print(json.dumps({"part": "folder", "a name this system knows": all(known.values()), "each": known}))
