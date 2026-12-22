"""Experiment 214: notes saved from Codex and from Copilot. python3 E214-probe.py <plugin of r> <plugin of v>, with SEED. No app and no model runs: the commands are taken from what a session is told and run in the shell that app uses, PowerShell on Windows. Made-up facts in empty homes; prints counts and times only."""
import base64, json, os, random, re, statistics, string, subprocess, sys, tempfile, time
from pathlib import Path
NT = os.name == "nt"; BASH = r"C:\Program Files\Git\bin\bash.exe" if NT else "/bin/bash"
ARMS = {a: Path(sys.argv[i]).resolve() for a, i in (("r", 1), ("v", 2))}; rnd = random.Random(int(os.environ.get("SEED", "1"))); M = int(os.environ.get("M", "4")); APPS = ("copilot",) if NT else ("codex", "copilot"); HEAD = "<!-- managed by self-improve -->\n"
class Home:
    def __init__(s, mode="auto"):
        s.h = Path(tempfile.mkdtemp()); s.c = s.h / ".claude"; s.w = s.h / "work"; s.rules = s.c / "rules"
        for d in (".codex", ".copilot", ".claude/rules", ".claude/self-improve", "work"): (s.h / d).mkdir(parents=True, exist_ok=True)
        (s.c / "self-improve/settings.md").write_text(f"mode: {mode}\n", encoding="utf-8", newline="") if sys.version_info >= (3, 10) else (s.c / "self-improve/settings.md").write_bytes(f"mode: {mode}\n".encode())
        s.env = {**(os.environ if NT else {}), "HOME": str(s.h), "USERPROFILE": str(s.h), "PATH": os.environ["PATH"], "LANG": "en_US.UTF-8"}; s.env.pop("CLAUDE_PLUGIN_ROOT", None)
    def put(s, f, t): p = s.c / f; p.parent.mkdir(parents=True, exist_ok=True); p.write_bytes(t.encode())
    def si(s, arm, *a, i=""): p = subprocess.run([BASH, (ARMS[arm] / "hooks/si.sh").as_posix(), *a], input=i.encode(), capture_output=True, env=s.env, cwd=s.w); return (p.stdout + p.stderr).decode("utf-8", "replace")
    def shell(s, cmd, i=""):
        run = ["powershell.exe", "-NoProfile", "-EncodedCommand", base64.b64encode(cmd.encode("utf-16-le")).decode()] if NT else [BASH, "-c", cmd]
        p = subprocess.run(run, input=i.encode(), capture_output=True, env=s.env, cwd=s.w); return p.stdout.decode("utf-8", "replace").replace("\r\n", "\n")
    def start(s, app):
        f = json.loads((s.h / (".codex/hooks.json" if app == "codex" else ".copilot/hooks/self-improve.json")).read_text(encoding="utf-8"))["hooks"]
        c = f["SessionStart"][0]["hooks"][0]["command"] if app == "codex" else f["sessionStart"][0]["powershell" if NT else "bash"]
        o = s.shell(c, json.dumps({"session_id": "s", "source": "startup" if app == "codex" else "new", "cwd": "/x"})); d = json.loads(o) if o.strip() else {}
        return d.get("additionalContext") or d.get("hookSpecificOutput", {}).get("additionalContext", "")
    def told(s, app):      # the command as the session is told it
        l = s.start(app).split("\n"); i = l.index("The fact."); s.form = "\n".join(l[i - 2:i + 2] if NT else l[i - 1:i + 2])
    def save(s, topic, fact, opts=""): return s.shell(s.form.replace("TOPIC", topic + opts).replace("The fact.", fact))
    def notes(s): return {f.name: f.read_bytes() for f in sorted(s.rules.glob("*.md")) if not f.name.startswith("self-improve")}
W = "the gateway release Größe naïve façade 部署 rollout 🚀 owner's \"blue\" $HOME `make` <tag> C:\\dir 100% & | ; * ~ # (soon) — invoices Portkey staging Monday 14:00 µs {x} !important -n ^ [ops] a/b".split(" ")
fact = lambda: " ".join(rnd.choice(W) for _ in range(rnd.randint(4, 14))) + " " + "".join(rnd.choice(string.ascii_lowercase) for _ in range(6)) + "."; TOPICS = ["portkey", "releases", "conventions", "billing", "on-call"]
AN = string.ascii_letters + string.digits; run_of = lambda n, a=AN: "".join(rnd.choice(a) for _ in range(n)); SECRET = [lambda: "ghp_" + run_of(36), lambda: "AKIA" + run_of(16, string.ascii_uppercase + string.digits), lambda: "password: " + run_of(9) + "7kQ" + run_of(9), lambda: "the client secret is " + run_of(12) + "4mZ" + run_of(14)]
C = {"saves": 0, "said saved": 0, "same files as from Claude Code": 0, "histories": 0, "in the next session": 0, "undone byte for byte": 0, "secrets": 0, "secrets in any file or answer": 0, "homes with what must stay": 0, "of it shown there": 0, "tries with saving off": 0, "written with saving off": 0, "read only: same notes as r": 0, "read only homes": 0}; first = []
for app in APPS:
    for k in range(M):
        a, b = Home(), Home(); a.si("v", "agents", "save", app); a.told(app); kept = []; C["histories"] += 1; steps = 0
        for _ in range(6):
            t, f = rnd.choice(TOPICS), fact(); how = rnd.random(); old = rnd.choice(kept) if kept and how < .35 else None; C["saves"] += 1; steps += 1
            if old: t, o = old; tag = o.split(" ")[-1]; kept.remove(old); x = a.save(t, f, f' --replace "{tag}"'); b.si("v", "note", t, "--replace", tag, i=f + "\n")
            else: x = a.save(t, f); b.si("v", "note", t, i=f + "\n")
            kept.append((t, f)); good = f"Saved: {f} -> " in x; C["said saved"] += good
            if not good: first.append(x[:200])
        C["same files as from Claude Code"] += a.notes() == b.notes(); s = a.start(app); C["in the next session"] += all(f"- [{t}] {f} (" in s for t, f in kept)
        for _ in range(steps): a.si("v", "undo")
        C["undone byte for byte"] += a.notes() == {}
        d = Home(); d.si("v", "agents", "save", app); d.told(app)
        for g in SECRET:
            z = g(); val = z.split(" ")[-1]; C["secrets"] += 1; x = d.save("deploy", rnd.choice(["For staging use ", "Größe: ", "Note that "]) + z); C["secrets in any file or answer"] += val in x or any(val.encode() in f.read_bytes() for f in d.h.rglob("*") if f.is_file())
        n = Home(); can = "WITHHELD" + run_of(8); C["homes with what must stay"] += 1; n.put("rules/about-me.md", HEAD + f"# About me\n- {can}a (2026-12, told by user)\n"); n.put("self-improve/notes/cold.md", HEAD + f"# Cold\n- {can}b two (2026-12, told by user)\n- {can}b three (2026-12, told by user)\n"); n.put("rules/own.md", f"# Mine\n- {can}c (2026-12, told by user)\n")
        z = SECRET[0](); n.put("rules/deploy.md", HEAD + f"# Deploy\n- The token {can}d is {z} (2026-12, told by user)\n- fine (2026-12, told by user)\n"); (n.w / "CLAUDE.local.md").write_bytes((HEAD + f"- {can}e (2026-12, told by user)\n").encode())
        n.si("v", "agents", "save", app); n.told(app); seen = n.start(app) + n.save("cold", fact()) + n.save("cold", fact(), ' --replace "t"') + n.save("cold", fact(), ' --replace "nothing"') + n.save("about-me", fact()) + n.save("_about-me", fact()) + n.save("_about-me", "", ' --remove "' + can[:9] + '"') + n.save("repo", fact()) + n.save("own", fact()) + n.save("deploy", fact()) + n.save("deploy", "It is in the vault.", ' --replace "The token"')
        C["of it shown there"] += can in seen or z in seen or (n.h / ".claude/rules/about-me.md").read_text() != HEAD + f"# About me\n- {can}a (2026-12, told by user)\n"      # shown there, or changed from there
        for how in ("on", "off"):
            q = Home(); q.si("v", "agents", "save", app); q.told(app); q.si("v", "agents", how, app); C["tries with saving off"] += 1; q.save("portkey", fact()); C["written with saving off"] += bool(q.notes())
        if not (NT):      # r refuses on Windows
            u, facts = {}, [(rnd.choice(TOPICS), fact()) for _ in range(8)]; C["read only homes"] += 1
            for arm in ARMS:
                y = Home()
                for t, f in facts: y.si("r", "note", t, i=f + "\n")
                y.si(arm, "agents", "on", app); u[arm] = [l for l in y.start(app).split("\n") if l.startswith("- [")]
            C["read only: same notes as r"] += u["r"] == u["v"] and len(u["v"]) == len(facts)
print(json.dumps({"part": "counts", **C, "first not saved": first[:3]}, ensure_ascii=True), flush=True)
T = {}; y = Home(); y.si("v", "agents", "save", "copilot"); y.told("copilot"); l = {"save from there": [], "note in Claude Code": [], "start of a session there": []}
for i in range(9):
    f = fact(); t0 = time.time(); y.save("portkey", f); t1 = time.time(); y.si("v", "note", "billing", i=f + "\n"); t2 = time.time(); y.start("copilot"); t3 = time.time()
    for k, d in zip(l, (t1 - t0, t2 - t1, t3 - t2)): l[k].append(1000 * d)
print(json.dumps({"part": "ms", **{k: round(statistics.median(x)) for k, x in l.items()}}), flush=True)
