"""Experiment 213: one core, an adapter per app, fourth attempt. python3 E213-probe.py <plugin of r> <plugin of v>, with SEED, from the top of the repo. Random commands on made-up homes, both arms the same; prints counts and times only."""
import json, os, random, re, shutil, statistics, subprocess, sys, tempfile, time
from pathlib import Path
BASH = "/bin/bash" if os.name != "nt" else r"C:\Program Files\Git\bin\bash.exe"; NT = os.name == "nt"
ARMS = {"r": Path(sys.argv[1]).resolve(), "v": Path(sys.argv[2]).resolve()}; SEED = int(os.environ.get("SEED", "1")); N = int(os.environ.get("N", "12")); TURNS = int(os.environ.get("TURNS", "15"))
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
def step(rnd, u):
    j = lambda **k: json.dumps({"session_id": rnd.choice(["s1", "s1", "s2"]), "cwd": "@H/proj", "transcript_path": "@H/.claude/projects/x/s1.jsonl", **k}); t = rnd.choice(TOPICS); fact = f"u{u} " + " ".join(rnd.choice("deploys go through staging vault friday never always squash merge first green cluster".split()) for _ in range(6))
    app = rnd.choice(["codex", "copilot"])
    return rnd.choice([(["note", t, "--ok"], fact + "\n")] * 4 + [(["note", t, "--remove", "u", "--ok"], ""), (["undo"], ""), (["session-start"], j(source="startup")), (["prompt"], j(prompt=rnd.choice(MSG))), (["page"], "")]
        + [(["agents", "on", app], "")] * 3 + [(["agents", "off", app], ""), (["agents", "status"], ""), (["agents"], ""), (["agents", "maybe"], ""), (["agents", "on", rnd.choice(["cursor", "", "../codex", "Codex", "COPILOT", "codeX"])], ""), (["agent-start", rnd.choice(["cursor", "", "Codex"])], j(source="startup"))]
        + [(["agent-start", app], j(source=rnd.choice(["startup", "startup", "new", "clear", "resume", "compact", ""])))] * 6 + [(["@toml", rnd.choice(["hooks = false\n", "[[hooks.Stop]]\n", ""])], ""), (["@other", app], ""), (["@guard", rnd.choice(["off", "on"])], "")])
C = {"lives": N, "commands": 0, "starts that got notes": 0, "same exit, output and errors": 0, "same files afterwards": 0, "commands with an error text": 0}; kinds = {}; odd = []
for s in range(N):
    BORN = START + (86400 if s % 2 else -86400)        # in every other home the plugin is newer than every page
    rnd = random.Random(SEED * 1000 + s); settings = rnd.choice(["", "- mode: auto\n", "- mode: auto\n- loaded_notes: 300\n", "- steer: full\n", "- secret_guard: off\n"]); lines = "".join(json.dumps({"type": "user", "sessionId": "s1", "timestamp": "2026-12-07T10:00:00Z", "message": {"role": "user", "content": m}}) + "\n" + json.dumps({"type": "assistant", "sessionId": "s1", "message": {"role": "assistant", "model": rnd.choice(["claude-haiku-5-5", "claude-opus-5-6"]), "content": [{"type": "text", "text": "It fails unless STAGE is set. Got it."}]}}) + "\n" for m in rnd.sample(MSG, 5))
    first = [(["note", "deploys", "--ok"], "deploys go through staging first\n")] + [x for app in ("codex", "copilot") for x in ((["agents", "on", app], ""), (["agent-start", app], json.dumps({"session_id": "s1", "cwd": "@H/proj", "source": "startup"})))]      # every home has one start in each app with a note to give
    todo = [(*x, "2026-12-08") for x in first] + [(*step(rnd, u), f"2026-12-{8 + u // 4:02d}") for u in range(60)]; seen = {}
    for arm in ARMS:
        h = Home(arm); h.log.write_text(lines, encoding="utf-8"); seen[arm] = []
        if settings: (h.h / ".claude/self-improve/settings.md").write_text(settings)
        h.tick(0)
        for u, (a, i, day) in enumerate(todo): o = h.run(a, i, day); h.tick(u + 1); seen[arm].append((o, h.files()))
    for (a, _, _), (o, f), (o2, f2) in zip(todo, seen["r"], seen["v"]):
        C["commands"] += 1; kinds[a[0]] = kinds.get(a[0], 0) + 1; C["same exit, output and errors"] += o == o2; C["same files afterwards"] += f == f2; C["commands with an error text"] += bool(o2[2]) and a[0] != "nonsense"
        C["starts that got notes"] += a[0] == "agent-start" and "told by user" in o2[1]
        if (o != o2 or f != f2) and len(odd) < 4: odd.append([a[0], o == o2, [k for k in {**f, **f2} if f.get(k) != f2.get(k)][:3]])
shutil.rmtree(PLACE, ignore_errors=True)
print(json.dumps({"part": "the same", **C, "kinds of command": len(kinds), "first differences": odd}), flush=True)
T = {}
with tempfile.TemporaryDirectory() as d:
    J = lambda **k: json.dumps({"session_id": "s1", "cwd": Path(d).as_posix(), **k})
    for name, a, i in [("prompt", ["prompt"], J(prompt="run the tests")), ("rules", ["rules"], J()), ("session-start", ["session-start"], J(source="startup")), ("subagent", ["subagent"], J(agent_type="general-purpose")), ("tool-failed", ["tool-failed"], J(tool_name="Bash", error="exit 1")), ("page-refresh", ["page-refresh"], J()), ("note", ["note", "about-me"], "I work in Utrecht"), ("status", ["status", "s1"], ""), ("history", ["history"], ""), ("agents status", ["agents", "status"], ""), ("agent-start", ["agent-start", "codex"], J(source="startup"))]:
        if name == "agent-start": (Path(d) / ".codex").mkdir(exist_ok=True); subprocess.run([BASH, (ARMS["r"] / "hooks/si.sh").as_posix(), "agents", "on", "codex"], capture_output=True, cwd=d, env={**os.environ, "HOME": d, "USERPROFILE": d, "CLAUDE_PLUGIN_ROOT": str(ARMS["r"])})
        took = {x: [] for x in ARMS}
        for k in range(TURNS + 1):
            for x in (("r", "v") if k % 2 else ("v", "r")):
                t0 = time.time(); subprocess.run([BASH, (ARMS[x] / "hooks/si.sh").as_posix(), *a], input=i, capture_output=True, text=True, cwd=d, env={**os.environ, "HOME": d, "USERPROFILE": d, "CLAUDE_PLUGIN_ROOT": str(ARMS[x])})
                if k: took[x].append(time.time() - t0)
        T[name] = {x: round(1000 * statistics.median(took[x]), 1) for x in ARMS}
print(json.dumps({"part": "ms", **T}), flush=True)
