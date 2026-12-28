"""Experiment 367: probe.py RELEASED VARIANT [bash|powershell|pwsh]. Two faults around installing and removing, in made-up homes. No model, no account.
A: notes, a state file or both, but no settings and no log: is the user asked first? B: the plugin is removed or switched off in Claude Code: does another app still get the notes?
B is done with files like Claude Code's own, and with the real Claude Code (install, disable, enable, uninstall) when it is on this machine; only with bash. The random part is fixed by SEED."""
import json, os, random, re, shutil, subprocess, sys, tempfile
from pathlib import Path
ARMS = {"released": Path(sys.argv[1]).resolve(), "variant": Path(sys.argv[2]).resolve()}; SH = sys.argv[3] if len(sys.argv) > 3 else "bash"; NT = os.name == "nt"
R = random.Random(int(os.environ.get("SEED", "1"))); REPO = Path(__file__).resolve().parents[3]; HEAD = "<!-- managed by self-improve -->\n"
BASH = r"C:\Program Files\Git\bin\bash.exe" if NT else "/bin/bash"; COUNT = {}
def tally(arm, what, good, detail=""):
    c = COUNT.setdefault((what, arm), [0, 0]); c[0] += bool(good); c[1] += 1
    if not good and arm == "variant": print("MISS", what, "|", str(detail)[:700], flush=True)
def home(): t = Path(tempfile.mkdtemp(prefix="e367 ")).resolve(); h = t / R.choice(["kim", "Zo\u00eb O'Neil", "a b & c"]); (t / "proj").mkdir(); (h / ".claude").mkdir(parents=True); return h
def env(h, **more):
    e = {k: v for k, v in os.environ.items() if not k.startswith(("CLAUDE", "ANTHROPIC")) and k.upper() != "PSMODULEPATH"}; return {**e, "HOME": str(h), "USERPROFILE": str(h), **more}
def si(plug, h, *a, stdin=""):
    if SH == "bash": cmd, inp = [BASH, (plug / "hooks/si.sh").as_posix(), *a], stdin
    else:
        call = f"& '{str(plug / 'hooks/win/si.ps1').replace(chr(39), chr(39) * 2)}' " + " ".join(a); hook = a[0] == "session-start"
        cmd, inp = [SH, "-NoProfile", "-NonInteractive", "-ExecutionPolicy", "Bypass", "-Command", call if hook else f"@'\n{stdin.strip()}\n'@ | {call}"], stdin if hook else ""
    p = subprocess.run(cmd, input=inp.encode(), capture_output=True, env=env(h, CLAUDE_PLUGIN_ROOT=str(plug)), cwd=h.parent / "proj", timeout=120); return p.returncode, p.stdout.decode("utf-8", "replace"), p.stderr.decode("utf-8", "replace")
def files(d): return {f.relative_to(d).as_posix(): f.read_bytes() for f in d.rglob("*") if f.is_file()} if d.exists() else {}
def topic(): return R.choice(["gateway", "deploys", "kafka", "working-style", "about-me"]) + R.choice(["", "-eu", "-2"])
def facts(n): return "".join(f"- {R.choice(['calls', 'alerts', 'deploys'])} go to {R.choice(['north', 'south', 'west'])} {R.randrange(10**6)} (2026-{R.randint(10, 12)}, {R.choice(['told by user', 'found by Claude'])})\n" for _ in range(n))
STATE = "<!-- self-improve state: bookkeeping, not notes -->\n# self-improve state\n- cleanup_due: 2027-01-07 (x)\n- digest_due: 2027-12-15 (x)\n\n## Done once\n"
start = json.dumps({"session_id": "s1", "source": "startup"})
def world(h, kind):
    c = h / ".claude"; put = lambda p, t: ((c / p).parent.mkdir(parents=True, exist_ok=True), (c / p).write_bytes(t.encode()))
    if "notes" in kind: [put(f"rules/{topic()}.md", HEAD + "# x\n" + facts(R.randint(1, 5))) for _ in range(R.randint(1, 3))]
    if "cold" in kind: put(f"self-improve/notes/{topic()}.md", HEAD + "# x\n" + facts(2))
    if "state" in kind: put("rules/self-improve-state.md", STATE)
    if "own" in kind: put("rules/mine.md", "# mine\n- by hand\n"); put("CLAUDE.md", "# me\n")
    if "log" in kind: put("self-improve/log.md", "- 2026-11-12 x.md: created with 2 lines\n")
    for m in ("auto", "ask"):
        if m in kind: put("self-improve/settings.md", f"mode: {m}\ncap: 40\n")
def part_a():
    asks = ["notes", "cold", "state", "notes state", "notes cold state own", "own", ""]; keeps = {"notes log": None, "notes state log": None, "notes auto": "auto", "auto": "auto", "notes state ask": "ask", "log auto notes": "auto"}
    for i in range(3):
        for kind in asks + list(keeps):
            s = R.getstate()
            for arm, plug in ARMS.items():
                R.setstate(s); h = home(); world(h, kind); c = h / ".claude"; sf = c / "self-improve/settings.md"; was = files(c); mode = lambda: (re.findall(r"^mode: (\w+)", sf.read_text(), re.M) or [None])[0] if sf.exists() else None
                rc, out, err = si(plug, h, "session-start", stdin=start); asked = "self-improve is installed." in out
                held = files(c); lines = lambda f: sorted(l for k, v in f.items() if "state" not in k and k.startswith(("rules/", "self-improve/notes/")) for l in v.decode().splitlines() if l.startswith("- ") and "20" in l and "(" in l and not k.endswith("index.md"))      # a topic that lies in both folders is joined, so the lines count and not the files
                tally(arm, "A: every note, and the user's own files, are as they were", lines(held) == lines(was) and all(held.get(k) == was.get(k) for k in ("CLAUDE.md", "rules/mine.md")), (kind, sorted(held)))
                if kind in asks:
                    tally(arm, "A: no choice made here: the welcome, and mode ask", rc == 0 and asked and mode() == "ask", (kind, rc, out[-300:], err))
                    n = files(c / "rules"); rc, out, err = si(plug, h, "note", "zeta", stdin="the zeta release is on Mondays\n"); tally(arm, "A: no choice made here: nothing is saved without a yes", "zeta.md" not in files(c / "rules") and "nothing was written" in out, (kind, out, err))
                    rc, out, err = si(plug, h, "session-start", stdin=start); tally(arm, "A: the welcome comes once", "self-improve is installed." not in out, (kind, out[-300:]))
                else: tally(arm, "A: someone who has used it: no welcome, the settings as they were", rc == 0 and not asked and mode() == keeps[kind] and was.get("self-improve/settings.md") == files(c).get("self-improve/settings.md"), (kind, rc, out[-300:], err))
APPS = ["copilot"] if NT else ["codex", "copilot"]
def gets(plug, h, app, gives, arm, what, runner=None):
    c = h / ".claude"; run = lambda *a, stdin: subprocess.run([BASH, *a], input=stdin.encode(), capture_output=True, env=env(h), cwd=h.parent / "proj", timeout=60)
    call = [runner.as_posix()] if runner else [(plug / "hooks/si.sh").as_posix()]; was = files(c / "rules")
    p = run(*call, *([app] if runner else ["agent-start", app]), stdin='{"source":"startup"}'); out = p.stdout.decode("utf-8", "replace")
    tally(arm, f"B: {what}: " + ("the notes arrive" if gives else "nothing is handed over"), p.returncode == 0 and (("fact-in-notes" in out) if gives else out == ""), (app, out[:200], p.stderr))
    p = run(*call, *(["save", app] if runner else ["agent-save", app]), "zeta", "--ok", stdin=f"zeta is on day {R.randrange(10**6)}\n"); out = p.stdout.decode("utf-8", "replace")
    tally(arm, f"B: {what}: " + ("a save is made" if gives else "a save is refused with the reason, no file changes"), out.startswith("Saved:") if gives else (out.startswith("Not saved:") and files(c / "rules") == was), (app, out, p.stderr))
def part_b_files():
    key = lambda m: f'"self-improve@{m}"'; one = '[{"scope": "%s", "version": "0.2.2"}]'
    cases = [("installed", 1, lambda m: ("{%s: %s}" % (key(m), one % "user"), "{%s: true}" % key(m))), ("installed for one project", 1, lambda m: ("{%s: %s}" % (key(m), one % "project"), "{}")), ("updated, the old copy runs", 1, lambda m: ("{%s: %s}" % (key(m), one % "user"), "{%s: true}" % key(m))),
             ("another plugin is off", 1, lambda m: ('{"other@m": [], %s: %s}' % (key(m), one % "user"), '{"other@m": false, %s: true}' % key(m))), ("no list and no settings", 1, lambda m: (None, None)), ("not from Claude Code's cache", 1, None),
             ("removed", 0, lambda m: ("{}", "{}")), ("removed, another plugin stays", 0, lambda m: ('{"other@%s": []}' % m, '{"other@%s": true}' % m)), ("switched off", 0, lambda m: ("{%s: %s}" % (key(m), one % "user"), "{%s:%sfalse}" % (key(m), R.choice(["", " ", "\n  "]))))]
    for app in APPS:
        for what, gives, make in cases:
            s = R.getstate()
            for arm, src in ARMS.items():
                R.setstate(s); h = home(); c = h / ".claude"; m = R.choice(["koenrohrer", "my-market"]); plug = c / f"plugins/cache/{m}/self-improve/0.2.1" if make else h.parent / "clone/plugin"; shutil.copytree(src, plug)
                inst, sets = make(m) if make else ("{}", "{}")
                if inst: (c / "plugins").mkdir(exist_ok=True); (c / "plugins/installed_plugins.json").write_text('{\n  "version": 2,\n  "plugins": %s\n}' % inst)
                if sets: (c / "settings.json").write_text('{"model": "opus", "enabledPlugins": %s}' % sets)
                (c / "rules").mkdir(); (c / "rules/portkey.md").write_text(HEAD + "# P\n- a fact-in-notes (2026-11, told by user)\n"); (c / "self-improve").mkdir(); (c / "self-improve/settings.md").write_text(f"mode: ask\n{app}_notes: save\n")
                gets(plug, h, app, gives, arm, what)
def part_b_real():
    exe = shutil.which("claude")
    if not exe: print("NOT RUN: Claude Code is not on this machine"); return
    for arm, src in ARMS.items():
        h = home(); c = h / ".claude"; m = h.parent / "market"; shutil.copytree(src, m / "plugin"); shutil.copytree(REPO / ".claude-plugin", m / ".claude-plugin")
        (h / ".codex").mkdir(); (h / ".copilot").mkdir(); name = json.loads((m / ".claude-plugin/marketplace.json").read_text(encoding="utf-8"))["name"]
        def cc(*a): p = subprocess.run([exe, "plugin", *a], capture_output=True, env=env(h, DISABLE_AUTOUPDATER="1"), cwd=h.parent, stdin=subprocess.DEVNULL, timeout=120); tally(arm, "B: Claude Code's own commands work", p.returncode == 0, (a, p.stdout, p.stderr))
        cc("marketplace", "add", str(m)); cc("install", f"self-improve@{name}"); plug = sorted((c / f"plugins/cache/{name}/self-improve").iterdir())[-1]
        si(plug, h, "session-start", stdin=start); (c / "rules/portkey.md").write_text(HEAD + "# P\n- a fact-in-notes (2026-11, told by user)\n")
        for app in APPS: rc, out, err = si(plug, h, "agents", "save", app); tally(arm, "B: the app is switched on", "gets your notes" in out, out + err)
        run = c / "self-improve/agent-notes.sh"
        for step, gives in (((), 1), (("disable",), 0), (("enable",), 1), (("uninstall",), 0)):
            if step: cc(*step, f"self-improve@{name}")
            for app in APPS: gets(plug, h, app, gives, arm, f"the real Claude Code, after {step[0] if step else 'install'}", run)
part_a()
if SH == "bash": part_b_files(); part_b_real()
bad = 0; seen = {}
for (what, arm), (g, n) in COUNT.items(): seen.setdefault(what, {})[arm] = f"{g} of {n}"; bad += arm == "variant" and g < n
for what, x in seen.items(): print(f"{what}: released {x.get('released')}, variant {x.get('variant')}")
fault = [w for w in seen if w.startswith(("A: no choice made here", "B: removed", "B: switched off", "B: the real Claude Code, after disable", "B: the real Claude Code, after uninstall"))]
blind = [w for w in fault if COUNT[w, "released"][0] == COUNT[w, "released"][1]]      # the released plugin has to show the fault, or the test does not see it
if blind: print("THE TEST SEES NO FAULT IN THE RELEASED PLUGIN:", blind)
print("RESULT", "passed" if not bad and not blind else "FAILED"); sys.exit(bool(bad or blind))
