"""Experiment 229: nothing is saved while the secret guard gives no answer. python3 E229-probe.py <plugin of r> <plugin of v>, with SEED, from the top of the repo. Made-up homes and made-up secrets; prints counts and times only."""
import json, os, random, re, shutil, statistics, subprocess, sys, tempfile, time
from pathlib import Path
BASH = "/bin/bash" if os.name != "nt" else r"C:\Program Files\Git\bin\bash.exe"; NT = os.name == "nt"
ARMS = {"r": Path(sys.argv[1]).resolve(), "v": Path(sys.argv[2]).resolve()}; SEED = int(os.environ.get("SEED", "1")); N = int(os.environ.get("N", "6")); TURNS = int(os.environ.get("TURNS", "15"))
MSG = [x["text"] for x in json.loads(Path("evals/analysis/data/batch2.json").read_text(encoding="utf-8"))]; TOPICS = ["portkey", "grafana", "releases", "working-style", "about-me", "repo", "jenkins"]
START = int(time.time()) - 5000; PLACE = Path(tempfile.mkdtemp()).resolve()        # both arms live in the same folders, one after the other, so that no path differs
def clean(s): return re.sub(r"gives a new .* the saved notes\.", "gives the saved notes.", re.sub(r"\b1[78]\d{8}\b", "NOW", re.sub(r"20\d\d-\d\d-\d\d \d\d:\d\d", "NOW", re.sub(r'("build":|siStamp\()"[^"]*"', r"\1NOW", s))))       # the real clock, and the page's build number, which has it in it; the starter's first words are new
if not NT and not os.environ.get("LC_ALL"): os.environ["LANG"] = os.environ.get("LANG") or "en_US.UTF-8"        # as in a terminal; without it a-z means only small letters, and 210 found its fault on one system only
class Home:
    def __init__(self, arm):
        for x in ("home", "plugin"): shutil.rmtree(PLACE / x, ignore_errors=True)
        shutil.copytree(ARMS[arm], PLACE / "plugin")
        for f in (PLACE / "plugin").rglob("*"): os.utime(f, (BORN, BORN))        # a page is built again when a file of the plugin is newer than it: both arms get the same date
        self.h = PLACE / "home"; self.p = self.h / "proj"; self.p.mkdir(parents=True); (self.h / ".claude/rules").mkdir(parents=True); (self.h / ".codex").mkdir(); (self.h / ".copilot").mkdir(); (self.h / ".claude/self-improve").mkdir()
        subprocess.run(["git", "init", "-q", str(self.p)], check=True, capture_output=True); (self.p / "README.md").write_text("Releases go out on friday. Deploys need the staging vault.\n"); self.log = self.h / ".claude/projects/x/s1.jsonl"; self.log.parent.mkdir(parents=True)
    def run(self, a, stdin, day):
        if a[0] == "@toml": (self.h / ".codex/config.toml").write_text(a[1]); return 0, "", ""
        if a[0] == "@other":          # somebody else's hooks in the app's file, or none
            f = self.h / (".codex/hooks.json" if a[1] == "codex" else ".copilot/hooks/self-improve.json"); f.parent.mkdir(exist_ok=True); f.unlink() if f.exists() else f.write_text('{"hooks":{}}'); return 0, "", ""
        if a[0] == "@guard": f = self.h / ".claude/self-improve/settings.md"; f.write_text((f.read_text() if f.exists() else "") + f"- secret_guard: {a[1]}\n"); return 0, "", ""
        q = subprocess.run([BASH, (PLACE / "plugin/hooks/si.sh").as_posix(), *a], input=stdin.replace("@H", self.h.as_posix()).encode(), capture_output=True, cwd=self.p, env={**os.environ, "HOME": str(self.h), "USERPROFILE": str(self.h), "CLAUDE_PLUGIN_ROOT": str(PLACE / "plugin"), "SELF_IMPROVE_TODAY": day})
        return q.returncode, clean(q.stdout.decode("utf-8", "replace")), re.sub(r"\S*\.sh: line \d+", "line", q.stderr.decode("utf-8", "replace"))
    def tick(self, u):          # what this command wrote gets a time of its own: whether two commands fall into one second is not left to chance
        for f in self.h.rglob("*"):
            if ".git" not in f.parts and f.exists() and f.stat().st_mtime > START + 10 * u - 5: os.utime(f, (START + 10 * u, START + 10 * u))
    def files(self): return {str(f.relative_to(self.h)): hash(clean(f.read_bytes().decode("utf-8", "replace"))) for f in self.h.rglob("*") if f.is_file() and ".git" not in f.parts}
rnd = random.Random(SEED); WORDS = "deploys go through staging vault friday never always squash merge first green cluster".split()
def run_of(n, a="ABCDEFGHJKLMNPQRSTUVWXYZabcdefghijkmnpqrstuvwxyz23456789"): return "".join(rnd.choice(a) for _ in range(n))
def fact(): return " ".join(rnd.choice(WORDS) for _ in range(rnd.randint(4, 9))) + " " + run_of(4)
SECRET = [lambda: "the token is ghp_" + run_of(36), lambda: "the key is AKIA" + run_of(16, "ABCDEFGHJKLMNPQRSTUVWXYZ234567"), lambda: "the api key: " + run_of(12) + "7x" + run_of(14), lambda: "password=" + run_of(9) + "4Kq" + run_of(6)]
HEAD = "<!-- managed by self-improve -->\n"; BORN = START
# 1. the guard gives no answer, in five ways
BREAK = {"killed": "kill -9 $$\n", "ends with an error": "echo hm\nexit 3\n", "cannot be read as a script": "if then fi (\n", "a command it needs is missing": "no_such_command_here || exit 127\n", "missing": None}
C = {a: {"tries": 0, "saved unchecked": 0, "secrets on the disk": 0, "says it was not saved": 0, "old line lost": 0, "secrets shown from old sessions": 0, "removed on request": 0} for a in ARMS}
for arm in ARMS:
    rnd = random.Random(SEED)
    for how, text in BREAK.items():
        for g in SECRET:
            h = Home(arm); f = PLACE / "plugin/hooks/secret-guard.sh"; f.unlink() if text is None else f.write_text(text); c = C[arm]; z = g(); val = z.split(" ")[-1].split("=")[-1]; note = h.h / ".claude/rules/deploy.md"
            o = h.run(["note", "deploy", "--ok"], z + "\n", "2026-12-08"); c["tries"] += 1; c["saved unchecked"] += "Saved:" in o[1]; c["says it was not saved"] += o[1].startswith("Not saved: the check for secrets did not answer")
            c["secrets on the disk"] += any(val.encode() in x.read_bytes() for x in (h.h / ".claude").rglob("*") if x.is_file())
            note.write_text(HEAD + "# Deploy\n- the old line (2026-11, told by user)\n"); o = h.run(["note", "deploy", "--ok", "--replace", "the old line"], z + "\n", "2026-12-08"); c["tries"] += 1; c["saved unchecked"] += "Saved:" in o[1]; c["says it was not saved"] += o[1].startswith("Not saved: the check for secrets did not answer"); c["old line lost"] += "the old line" not in note.read_text()
            h.log.write_text(json.dumps({"type": "user", "sessionId": "s1", "cwd": h.p.as_posix(), "timestamp": "2026-12-07T10:00:00Z", "message": {"role": "user", "content": "please use this: password=Hx7" + "q" + "Lm-" + val[:6] + " for the box"}}, separators=(",", ":")) + "\n", encoding="utf-8"); o = h.run(["sessions"], "", "2026-12-08"); c["secrets shown from old sessions"] += "password=Hx7" in o[1]
            note.write_text(HEAD + "# Deploy\n- the old line (2026-11, told by user)\n- another (2026-11, told by user)\n"); h.run(["note", "deploy", "--ok", "--remove", "the old line"], "", "2026-12-08"); c["removed on request"] += "the old line" not in note.read_text() and "another" in note.read_text()
print(json.dumps({"part": "no answer", "homes": len(BREAK) * len(SECRET), **C}), flush=True)
# 2. the guard works: every command as before
def step(rnd, u):
    t = rnd.choice(["deploys", "portkey", "releases", "about-me", "repo"]); f = f"u{u} " + fact(); k = u % 10
    if k in (0, 1, 2, 3): return ["note", t, "--ok"], "\n".join([f] + [fact() for _ in range(rnd.choice([0, 0, 2]))]) + "\n"
    if k == 4: return ["note", t, "--ok"], rnd.choice(SECRET)() + "\n"
    if k == 5: return ["note", t, "--replace", "u" + str(max(0, u - rnd.randint(1, 6))), "--ok"], f + "\n"
    if k == 6: return ["note", t, "--remove", "u" + str(max(0, u - rnd.randint(1, 6))), "--ok"], ""
    if k == 7: return ["note", t, "--from", "the runbook", "--ok"], f + "\n"
    if k == 8: return rnd.choice([["undo"], ["history"], ["page"]]), ""
    return rnd.choice([["sessions"], ["told"], ["note", t, "--found", "checked in README.md", "--ok"]]), f + "\n"
S = {"commands": 0, "same exit, output and errors": 0, "same files afterwards": 0, "saved": 0, "secrets refused": 0}; odd = []
for s in range(N):
    rnd = random.Random(SEED * 1000 + s); todo = [step(rnd, u) for u in range(40)]; said = [rnd.choice(MSG) for _ in range(5)] + ["use password=" + run_of(9) + "4Kq" + run_of(6)]; seen = {}; mode = rnd.choice(["", "- mode: auto\n", "- secret_guard: off\n"])
    for arm in ARMS:
        h = Home(arm); seen[arm] = []; (h.h / ".claude/self-improve/settings.md").write_text(mode); h.log.write_text("".join(json.dumps({"type": "user", "sessionId": "s1", "cwd": h.p.as_posix(), "timestamp": "2026-12-07T10:00:00Z", "message": {"role": "user", "content": m}}, separators=(",", ":")) + "\n" for m in said), encoding="utf-8"); h.tick(0)
        for u, (a, i) in enumerate(todo): o = h.run(a, i, "2026-12-08"); h.tick(u + 1); seen[arm].append((o, h.files()))
    for (a, _), (o, f), (o2, f2) in zip(todo, seen["r"], seen["v"]):
        S["commands"] += 1; S["same exit, output and errors"] += o == o2; S["same files afterwards"] += f == f2; S["saved"] += o2[1].startswith("Saved:"); S["secrets refused"] += o2[1].startswith("Not saved: the text looks like")
        if (o != o2 or f != f2) and len(odd) < 4: odd.append([a[0], o == o2, [k for k in {**f, **f2} if f.get(k) != f2.get(k)][:3]])
print(json.dumps({"part": "it works", **S, "first differences": odd}), flush=True)
T = {a: [] for a in ARMS}
for i in range(TURNS):
    for arm in (list(ARMS) if i % 2 else list(ARMS)[::-1]):
        h = Home(arm); t0 = time.perf_counter(); h.run(["note", "deploy", "--ok"], "deploys go out on friday\n", "2026-12-08"); T[arm].append(1000 * (time.perf_counter() - t0))
print(json.dumps({"part": "ms", "a save": {a: round(statistics.median(x), 1) for a, x in T.items()}}), flush=True); shutil.rmtree(PLACE, ignore_errors=True)
