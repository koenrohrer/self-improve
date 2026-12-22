"""Experiment 217: long requests. python3 E217-probe.py <plugin of r> <plugin of v>, with SEED: made-up requests of 100 to 40,000 letters, in homes where some topics wait outside the session. Both arms get the same request; prints counts and times only."""
import json, os, random, re, shutil, subprocess, sys, tempfile, time
from pathlib import Path
BASH = "/bin/bash" if os.name != "nt" else r"C:\Program Files\Git\bin\bash.exe"; ARMS = {"r": Path(sys.argv[1]).resolve(), "v": Path(sys.argv[2]).resolve()}; SEED = int(os.environ.get("SEED", "1")); N = int(os.environ.get("N", "60")); rnd = random.Random(SEED); LIMIT = 5
TOP = {"grafana": "dashboards panels alerts oncall", "launchdarkly": "flags owners cleanup kill", "helm-charts": "values release rollback namespace", "postmortems": "incident timeline blameless review", "warehouse": "tables partitions backfill queries", "terraform": "modules state drift plan"}
OLD = [x["text"] for x in json.loads(Path("evals/analysis/data/batch2.json").read_text(encoding="utf-8"))]; FILL = "the build log says step nine passed see staging/run-42; (ok) {exit: 0} * ? [a-z]* it's \"fine\" $HOME \\d+ naïve – für 日本 — e.g. src/app_main.py:42 100% #7 a|b <tag> `ls -la` ~/x &&".split()
def home(arm):
    h = Path(tempfile.mkdtemp()).resolve(); (h / ".claude/self-improve").mkdir(parents=True); e = {**os.environ, "HOME": h.as_posix(), "USERPROFILE": str(h), "LANG": "en_US.UTF-8", "SI_TODAY": "2026-12-21", "CLAUDE_PLUGIN_ROOT": str(ARMS[arm])}
    (h / ".claude/self-improve/settings.md").write_text("mode: auto\nloaded_notes: 60\npage_refresh: off\n"); run = lambda *a, i="": subprocess.run([BASH, (ARMS[arm] / "hooks/si.sh").as_posix(), *a], input=i.encode(), capture_output=True, env=e, cwd=h)
    for t, w in TOP.items(): run("note", t, "--ok", i="".join(f"The {x} of {t} are kept by the {x} owner in the {t} folder\n" for x in w.split()))
    run("session-start", i=json.dumps({"session_id": "s0", "cwd": h.as_posix(), "source": "startup"})); assert (h / ".claude/self-improve/notes/.keys").exists(); return h, run
def text(size):
    w = []
    while sum(map(len, w)) + len(w) < size: w += rnd.choice(OLD).split() if rnd.random() < .15 else [rnd.choice(FILL)]
    if rnd.random() < .6: t, ws = rnd.choice(list(TOP.items())); w.insert(rnd.randrange(min(len(w), 200) + 1), rnd.choice((t, t.replace("-", " "), t.rstrip("s"), t.upper(), " and ".join(rnd.sample(ws.split(), 2)), ws.split()[0])))
    return "".join(x + rnd.choice((" ", " ", " ", " ", "\n", ", ")) for x in w)
H = {a: home(a) for a in ARMS}; C = {"requests": 0, "short": 0, "short, the same": 0, "long": 0, "a topic named by v": 0, "topics that only r names": 0, "topics that only v names": 0}; late = {"r": 0, "v": 0}; worst = {"r": 0, "v": 0}; first = []
for i in range(N):
    size = rnd.randrange(100, 2000) if i % 2 else rnd.randrange(4000, 40000); p = text(size); d = json.dumps({"session_id": f"s{i + 1}", "cwd": "@H", "prompt": p}, ensure_ascii=bool(i % 4)); got = {}; C["requests"] += 1
    for a in ARMS:
        h, run = H[a]; t0 = time.time()
        if a == "r" and size > 6000 and sys.platform == "darwin": late["r"] += 1; continue           # up to minutes there with bash 3.2: not waited for, counted as late by the times below
        q = run("prompt", i=d.replace("@H", h.as_posix())); took = time.time() - t0; late[a] += took > LIMIT; worst[a] = max(worst[a], took); got[a] = q.stdout.decode("utf-8", "replace").replace(h.as_posix(), "@H").replace(ARMS[a].as_posix(), "@P")
    named = {a: set(re.findall(r"saved notes on ([\w-]+)", x)) for a, x in got.items()}; C["a topic named by v"] += bool(named["v"])
    if "r" in got:
        C["topics that only r names"] += len(named["r"] - named["v"]); C["topics that only v names"] += len(named["v"] - named["r"])
    if size < 2000:
        C["short"] += 1; C["short, the same"] += got["r"] == got["v"]
        if got["r"] != got["v"] and len(first) < 2: first.append([size, sorted(named["r"]), sorted(named["v"])])
    else: C["long"] += 1
S = {}
if sys.platform == "darwin":
    for size in (4500, 6000): p = ("the build log says step nine passed " * 400)[:size]; t0 = time.time(); H["r"][1]("prompt", i=json.dumps({"session_id": f"t{size}", "cwd": H["r"][0].as_posix(), "prompt": p})); S[f"r with {size} letters"] = round(time.time() - t0, 1)
for h, _ in H.values(): shutil.rmtree(h, ignore_errors=True)
print(json.dumps({"part": "requests", **C, "over 5 s": late, "longest, s": {a: round(x, 2) for a, x in worst.items()}, **S, "first differences": first}), flush=True)
