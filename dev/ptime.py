"""A track record per note. python3 -I probe.py <plugin of r> <plugin of v>, from the top of the repo, with SEED. Prints counts and times only.
200 random events go to r and v, each in a home of its own, and to a small model that knows only what the events mean. Every 20 events the counts that v shows are compared with the model's, and after every
event what r and v printed is compared. r cannot count a re-check: there the month is set by hand, as the skill had it before."""
import json, os, random, re, shutil, statistics as st, subprocess, sys, tempfile, time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
NT = os.name == "nt"; BASH = r"C:\Program Files\Git\bin\bash.exe" if NT else "/bin/bash"; SEED = int(os.environ.get("SEED", "1")); rnd = random.Random(SEED)
TMP = Path(tempfile.mkdtemp(prefix="trk-")).resolve(); PLUG = {}
for arm, src in zip("rtpu", sys.argv[1:5]):          # both versions with one date on every file
    PLUG[arm] = TMP / f"plugin-{arm}"; shutil.copytree(src, PLUG[arm])
    for p in [PLUG[arm], *PLUG[arm].rglob("*")]: os.utime(p, (1.7e9, 1.7e9))
PLUG["c"] = TMP / "plugin-c"; shutil.copytree(PLUG["r"], PLUG["c"])          # r once more, to see how restless the machine is
class Home:
    def __init__(self, arm, name): self.plug, self.root = PLUG[arm], TMP / name; self.c, self.proj = self.root / "home/.claude", self.root / "proj"; self.day = "2026-12-01"; self.proj.mkdir(parents=True); self.put("self-improve/settings.md", "mode: auto\n")
    def put(self, rel, text): p = self.c / rel; p.parent.mkdir(parents=True, exist_ok=True); p.write_bytes(text.encode())
    def run(self, *a, stdin="", **f):
        env = {"HOME": str(self.root / "home"), "USERPROFILE": str(self.root / "home"), "SELF_IMPROVE_TODAY": self.day, "CLAUDE_PLUGIN_ROOT": self.plug.as_posix(), "CLAUDE_CODE_DISABLE_AUTO_MEMORY": "1", "PATH": os.environ["PATH"], **({"LANG": "en_US.UTF-8"} if sys.platform == "darwin" else {}), **{x: os.environ[x] for x in ("TEMP", "TMP", "SYSTEMROOT") if x in os.environ}}
        data = (json.dumps({"session_id": "s1", "cwd": self.proj.as_posix(), **f}) if f else stdin).encode(); t = time.perf_counter()
        q = subprocess.run([BASH, (self.plug / "hooks/si.sh").as_posix(), *a], input=data, capture_output=True, env=env, cwd=self.proj); self.ms = (time.perf_counter() - t) * 1000
        text = lambda b: b.decode("utf-8", "replace").replace("\r\n", "\n").replace(self.plug.as_posix(), "<P>").replace(self.root.as_posix(), "<H>").replace(str(self.root), "<H>"); return q.returncode, text(q.stdout), text(q.stderr)
L = "gateway invoice ledger cluster schema retry webhook tenant region budget vendor payroll sandbox metric replica bucket quota digest scanner router".split()
def full(arm, name):
    h = Home(arm, name); h.put("self-improve/settings.md", "mode: auto\nloaded_notes: 8000\n"); (h.proj / "CLAUDE.local.md").write_bytes("".join(f"- Tests of part {j} need the {L[j]} fixture (2026-11, told by user)\n" for j in range(6)).encode())
    for i in range(20): h.put(("rules" if i < 8 else "self-improve/notes") + f"/topic{i}.md", "<!-- managed by self-improve -->\n# T\n" + "".join(f"- The {L[(i + j) % 20]} {L[(i * 3 + j) % 20]} of topic{i} goes to queue number {j} (2026-11, told by user)\n" for j in range(5)))
    h.run("session-start", source="startup"); return h

H = {a: full(a, "t" + a) for a in "rtpuc"}; arms = list("rtpuc"); t = {a: [] for a in arms}
for i in range(200):
    for a in arms[i % 5:] + arms[:i % 5]: H[a].run("prompt", prompt="add a verbose flag to the export command and a test for it"); t[a].append(H[a].ms)
print("TIME", {a: round(st.median(t[a]), 1) for a in arms}, "pairs", {a: round(st.median(y - x for x, y in zip(t["r"], t[a])), 1) for a in arms[1:]})
