"""Experiment 202: the history of changes to notes, and undo. python3 E202-probe.py <plugin of r> <plugin of v>, with SEED. Random changes to made-up notes; prints counts and times only."""
import json, os, random, statistics, subprocess, sys, tempfile, time
from pathlib import Path
BASH = "/bin/bash" if os.name != "nt" else r"C:\Program Files\Git\bin\bash.exe"
ARMS = {"r": Path(sys.argv[1]).resolve(), "v": Path(sys.argv[2]).resolve()}; SEED = int(os.environ.get("SEED", "1")); N = int(os.environ.get("N", "34"))
TOPICS = ["portkey", "grafana", "releases", "working-style", "about-me", "repo", "jenkins"]
WORDS = "deploy the gateway on staging after tests pass with green build never friday always squash merge ask first vault cluster région naïve $HOME `tick` a\\b \"quoted\" 100% *star* [x]".split(" ")
HEAD = "<!-- managed by self-improve -->\n# Portkey: how we use it\n"
def files(h, p):
    out = {f.name: f.read_bytes() for d in (h / ".claude/rules", h / ".claude/self-improve/notes") if d.exists() for f in d.glob("*.md") if f.name != "self-improve-index.md"}
    f = p / "CLAUDE.local.md"
    if f.exists() and f.read_bytes().strip(): out["repo"] = f.read_bytes()
    return out
plain = lambda fs: {k: v.removeprefix(b"\xef\xbb\xbf").replace(b"\r\n", b"\n").rstrip(b"\n") for k, v in fs.items()}
class Home:
    def __init__(self, arm, start):
        self.t = tempfile.TemporaryDirectory(); self.h = Path(self.t.name).resolve(); self.p = self.h / "proj"; self.p.mkdir(); self.arm = arm; self.took = []
        subprocess.run(["git", "init", "-q", str(self.p)], check=True, capture_output=True); (self.h / ".claude/rules").mkdir(parents=True)
        if start is not None: (self.h / ".claude/rules/portkey.md").write_bytes(start)
    def run(self, *a, stdin=""):
        t0 = time.time(); q = subprocess.run([BASH, (ARMS[self.arm] / "hooks/si.sh").as_posix(), *a], input=stdin.encode(), capture_output=True, cwd=self.p, env={**os.environ, "HOME": str(self.h), "USERPROFILE": str(self.h)})
        if a[0] == "note": self.took.append(time.time() - t0)
        return (q.stdout + q.stderr).decode("utf-8", "replace").replace("\r\n", "\n")
    def files(self): return files(self.h, self.p)
C = {"sequences": 0, "changes": 0, "same notes and reply as r": 0, "undos in order": 0, "sequences back byte for byte": 0, "one earlier change": 0, "refused, nothing touched": 0, "taken back and brought back": 0, "files of an unusual form": 0}
for s in range(N):
    rnd = random.Random(SEED * 1000 + s); start = None
    if rnd.random() < .6:
        x = HEAD + "\nSome words of mine.\n- old one (2026-10, told by user)\n- old two (2026-10, told by user)\n\n## More\n- old three (2026-10, told by user)\n" + ("" if rnd.random() < .5 else "\nlast words")
        form = (rnd.random() < .3, rnd.random() < .2); C["files of an unusual form"] += any(form) or not x.endswith("\n"); start = (b"\xef\xbb\xbf" if form[1] else b"") + (x.replace("\n", "\r\n") if form[0] else x).encode()
    r, v = Home("r", start), Home("v", start); snaps = [v.files()]; C["sequences"] += 1
    for u in range(rnd.randint(3, 14)):
        t = rnd.choice(TOPICS); have = [l.rstrip("\r") for f, b in v.files().items() if f in (t + ".md", t + "-notes.md") or f == t for l in b.decode().split("\n") if l.startswith("- ")]; k = rnd.random()
        new = lambda i=0: f"u{u}{'abc'[i]} " + " ".join(rnd.choice(WORDS) for _ in range(rnd.randint(3, 9)))
        if have and k < .3: a, i = ("note", t, "--remove", rnd.choice(have)[2:].split(" (20")[0]), ""
        elif have and k < .5: a, i = ("note", t, "--replace", rnd.choice(have)[2:].split(" (20")[0]), new() + "\n"
        else: a, i = ("note", t), "\n".join(new(j) for j in range(rnd.randint(1, 3))) + "\n"
        o = {h.arm: h.run(*a, stdin=i) for h in (r, v)}; C["changes"] += 1
        C["same notes and reply as r"] += o["r"].replace(str(r.h), "~") == o["v"].replace(str(v.h), "~") and plain(r.files()) == plain(v.files())
        if "Saved:" in o["v"] or "Removed:" in o["v"]: snaps.append(v.files())
    ids = [l.split("  ")[0] for l in v.run("history", "100").split("\n") if l[:1].isdigit()]
    for _ in range(3):
        if not ids: break
        x = rnd.choice(ids); was = v.files(); o = v.run("undo", x); mid = v.files(); C["one earlier change"] += 1
        if o.startswith("Not undone"): C["refused, nothing touched"] += mid == was
        else: v.run("undo", v.run("history", "1").split("  ")[0]); C["taken back and brought back"] += v.files() == was != mid
    good = True
    for want in reversed(snaps[:-1]): v.run("undo"); C["undos in order"] += 1; good = good and v.files() == want
    C["sequences back byte for byte"] += good and "no change is left" in v.run("undo")
    for x in (r, v): x.t.cleanup()
print(json.dumps({"part": "undo", **C}), flush=True)
# a secret that was saved while the guard was switched off, and then goes: removed, replaced or undone
an = "abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789"; rnd = random.Random(SEED); S = {"known to the guard": 0, "still in a file": {"r": 0, "v": 0}, "repeated in the reply": {"r": 0, "v": 0}}
for i in range(24):
    val = "a7" + "".join(rnd.choice(an) for _ in range(rnd.randint(20, 40))) + "Q9"; tool = rnd.choice(["sentry", "stripe", "vercel"]); line = [f"the {tool} api key: {val}", f"{tool.upper()}_TOKEN={val}", f"password for {tool}: {val}"][i % 3]; how = ("remove", "replace", "undo")[i // 3 % 3]
    with tempfile.TemporaryDirectory() as g:
        known = b"deny" in subprocess.run([BASH, (ARMS["v"] / "hooks/secret-guard.sh").as_posix()], input=json.dumps({"tool_name": "Write", "tool_input": {"file_path": f"{Path(g).as_posix()}/.claude/rules/note.md", "content": line}}).encode(), capture_output=True, env={**os.environ, "HOME": g, "USERPROFILE": g}).stdout
    if not known: continue
    S["known to the guard"] += 1
    for a in ARMS:
        if a == "r" and how == "undo": how_ = "remove"      # r has no undo: there the line is removed
        else: how_ = how
        b = Home(a, None); f = b.h / ".claude/self-improve/settings.md"; f.parent.mkdir(parents=True, exist_ok=True); f.write_text("- secret_guard: off\n")
        b.run("note", tool, stdin="releases are tagged by hand\n"); b.run("note", tool, stdin=line + "\n")
        o = b.run("undo") if how_ == "undo" else b.run("note", tool, "--" + how_, line[:12], stdin="" if how_ == "remove" else "it lives in the vault\n")
        S["still in a file"][a] += any(val in x.read_text(encoding="utf-8", errors="replace") for x in b.h.rglob("*") if x.is_file()); S["repeated in the reply"][a] += val in o; b.t.cleanup()
print(json.dumps({"part": "secrets, guard off", **S}), flush=True)
# what a save costs, with few changes behind it and with a full history: the two arms take turns, and each goes first half of the time
h = {a: Home(a, None) for a in ARMS}; cost = {}
def turns(k, first):
    for a in ARMS: h[a].took = []
    for i in range(k):
        for a in (("r", "v") if i % 2 else ("v", "r")): h[a].run("note", f"topic{i % 8}", stdin=f"fact number {first + i} about the cluster\n")
    return {a: round(1000 * statistics.median(h[a].took)) for a in ARMS}
cost["ms a save, few changes"] = turns(20, 0)
for i in range(20, 101): h["v"].run("note", f"topic{i % 8}", stdin=f"fact number {i} about the cluster\n"); h["r"].run("note", f"topic{i % 8}", stdin=f"fact number {i} about the cluster\n")
cost["ms a save, full history"] = turns(20, 200)
n = len({l.split(" ")[0] for l in (h["v"].h / ".claude/self-improve/history.md").read_text(encoding="utf-8").split("\n") if l.startswith("@")})
print(json.dumps({"part": "cost", "changes kept": n, **cost}), flush=True)
