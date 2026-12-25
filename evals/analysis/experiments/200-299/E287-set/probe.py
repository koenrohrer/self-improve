"""Experiment 287: the PowerShell core names no other app. python3 -I probe.py <plugin of r> <plugin of v>, from the top of a checkout with v's tests, with SEED, LIVES, EVENTS and PART (ps: Windows PowerShell 5.1 and PowerShell 7; bash).
The hooks of Claude Code, Codex and Copilot, each started with the command in its own hook file, in a random order with random inputs, in made-up homes; between them saves, undo and settings, so that the notes change.
Both arms get the same events in the same folders, one arm after the other, and are compared after every event: output, exit status, files. One JSON line for each part: counts, times and kinds only, never a text. All keys are fake."""
import collections, json, os, random, re, shutil, statistics, subprocess, sys, tempfile, time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
sys.path.insert(0, str(Path("dev").resolve()))
import test_copilot_windows as tc, test_secret_guard as tg, test_windows as tw
NT = os.name == "nt"; SEED = int(os.environ.get("SEED", "1")); LIVES = int(os.environ.get("LIVES", "12")); EVENTS = int(os.environ.get("EVENTS", "50")); PART = os.environ.get("PART", "ps" if NT else "bash")
ARMS = {a: Path(p).resolve() for a, p in zip("rv", sys.argv[1:3])}; TOP = Path(tempfile.mkdtemp(prefix="ad \u00e9 ")).resolve(); MONTH = "(2026-12, told by user)"; NOW = int(time.time()); BORN = NOW - 86400
def say(part, **k): print(json.dumps({"part": part, "seed": SEED, "on": PART, "system": sys.platform, **k}), flush=True)
def tree(p): return {f.relative_to(p).as_posix(): f.read_bytes() for f in p.rglob("*") if f.is_file()}
a, b = tree(ARMS["r"]), tree(ARMS["v"])
CLAUDE = {}; ALL = json.loads(a["hooks/hooks.json"])["hooks"]      # event -> its command. An entry with "args" is a program that Claude Code starts itself, without a shell: left out, and said
ARGS = sum("args" in h for l in ALL.values() for m in l for h in m["hooks"]); ALL = {e: [{"hooks": [h for h in m["hooks"] if "args" not in h]} for m in l] for e, l in ALL.items()}
say("files", differ=sorted(f for f in {**a, **b} if a.get(f) != b.get(f)), entries_with_args_left_out=ARGS)
for e, l in ALL.items():
    for i, h in enumerate(h for m in l for h in m["hooks"]): CLAUDE.setdefault(f"{e} {i}" if e == "SessionStart" else e, h["command"])      # two at the start: the rules, and the rest
GUARDS = [h["command"] for m in ALL["PreToolUse"] for h in m["hooks"]]; CLAUDE["PreToolUse"] = max(GUARDS, key=GUARDS.count); GUARDS = sorted(set(GUARDS))      # since experiment 291 there are two: one of them stops an edit when the guard gives no answer. The usual one is timed, and each event draws one
assert {h["command"] for l in ALL.values() for m in l for h in m["hooks"]} == {*CLAUDE.values(), *GUARDS}, "a hook is left out"
CO = json.loads(a["com.github.copilot/hooks/hooks.json"])["hooks"]; assert set(CO) == {"sessionStart", "preToolUse"}; START, GUARD = CO["sessionStart"][0], CO["preToolUse"][0]

def clean(s): return re.sub(r"\b1[78]\d{8}\b", "NOW", re.sub(r"20\d\d-\d\d-\d\d \d\d:\d\d(:\d\d)?", "NOW", re.sub(r'("build":|siStamp\()"[^"]*"', r"\1NOW", s)))      # the real clock, and the page's build number, which has it in it
def state(home):      # every file, and for the marks of a session also how many days ahead or back they are dated. Not AppData/Local/Microsoft: there PowerShell keeps notes of its own on how it started, never the same twice
    return {f.relative_to(home).as_posix(): (clean(f.read_bytes().decode("utf-8", "replace")), round((f.stat().st_mtime - time.time()) / 86400) if f.suffix == ".at" else 0) for f in home.rglob("*") if ".git" not in f.parts and f.is_file() and not f.relative_to(home).as_posix().startswith("AppData/Local/Microsoft/")}
def tick(home, u):      # bash: what this event wrote gets a time of its own, so that it is not left to chance whether two events fall into one second
    for f in home.rglob("*"):
        if ".git" not in f.parts and f.exists() and f.stat().st_mtime > NOW - 5000 + 10 * u - 5: os.utime(f, (NOW - 5000 + 10 * u,) * 2)
def gone_with(place):
    for _ in range(50):
        shutil.rmtree(place, ignore_errors=True)
        if not place.exists(): return
        time.sleep(.1)
WORDS = "deploys go through staging vault friday never always squash merge first green cluster caf\u00e9 it's \"quoted\" <b> 100% C:\\new $HOME".split()
def fact(r, u): return f"u{u} " + " ".join(r.choice(WORDS) for _ in range(r.randint(3, 8)))
def world(place, r, first=False):      # a made-up home, the same for both arms. FIRST: nothing of the plugin's is there yet
    home = place / "home"; proj = home / "my proj"; C = home / ".claude"
    for d in (proj, home / "other", C / "rules", C / "skills", C / "projects/-p", home / ".codex", home / ".copilot/hooks"): d.mkdir(parents=True, exist_ok=True)
    if r.random() < .5: subprocess.run(["git", "init", "-q", str(proj)], check=True, capture_output=True)
    (C / "projects/-p/s-1.jsonl").write_bytes(tw.talk([("tidy up", "Proposed: u1 goes. Shall I?"), r.choice(["yes, do that", "no, keep it", "forget the note about u1"])]).encode())
    (proj / "CLAUDE.local.md").write_bytes(f"- the repo's own {MONTH}\n".encode()); (home / "other/CLAUDE.local.md").write_bytes(f"- planted {MONTH}\n".encode())
    if first: return home, proj
    (C / "self-improve/fails").mkdir(parents=True)
    (C / "self-improve/settings.md").write_bytes(r.choice([b"mode: ask\n", b"mode: auto\n"]) + r.choice([b"", b"", b"cap: 5\n", b"copilot_notes: save\n", b"secret_guard: off\n", b"copilot_notes: on\ncodex_notes: on\n"]))
    for n in r.sample(["portkey", "grafana", "about-me", "working-style"], r.randint(2, 4)): (C / f"rules/{n}.md").write_bytes((tw.HEAD + f"# {n}\n" + "".join(f"- {fact(r, i)} {r.choice([MONTH, '(2026-11, found by Claude, check: `x`)'])}\n" for i in range(r.randint(1, 6))) + (f"- deploy password: {tw.V32} {MONTH}\n" if r.random() < .3 else "")).encode())
    if r.random() < .3: (C / "rules/mine.md").write_bytes(b"my own file\n")
    if r.random() < .7: (C / "self-improve/repos.list").write_bytes((proj.as_posix() + "\n").encode())
    if r.random() < .2: (home / ".copilot/hooks/self-improve.json").write_bytes(b'{"x":"bash agent-notes.sh"}'); (C / "self-improve/agent-notes.sh").write_bytes(b"exit 0\n")
    for n, days in (("old", 30), ("new", 2)): f = C / f"self-improve/fails/{n}.at"; f.write_bytes(b""); os.utime(f, (NOW - days * 86400,) * 2)
    return home, proj
CASES = tw.cases(); SAME = tc.same_cases("@P")
def spoil(r, raw):      # about one input in ten as no app should send it
    k = r.random(); p = r.randrange(len(raw) + 1)
    return raw if k > .12 else b"" if k < .01 else raw[:p] if k < .05 else raw[:p] + r.choice([b'"', b"\\", b"{", b"\xff", b"\n", b"null"]) + raw[p:] if k < .09 else b"[" + raw + b"]" if k < .1 else b"\xef\xbb\xbf" + raw
def packed(**k): return json.dumps(k, ensure_ascii=False).encode()
def draw(r, u, texts):
    """One event: (app, kind, what to run, input). @H and @P in it are the home and the project."""
    P = r.choice(["@P", "@P", "@P", "@H/other", "@H/.claude"]); sid = r.choice(["s-1", "s-1", "s-2", ""]); k = r.random()
    text = r.choice([r.choice(texts), "- " + fact(r, u), "- key " + tg.FAKE["github token"]]); path = r.choice(["@H/.claude/rules/portkey.md", "@H/.claude/rules/portkey.md", "@H/.claude/skills/x/SKILL.md", "@P/CLAUDE.local.md", "@P/a.txt", "rules/a.md", "../.claude/rules/a.md", "@H/.CLAUDE/rules/b.md"])
    if k < .22:      # saves and the like, so that there is something new to load
        t = r.choice(["portkey", "grafana", "repo", "about-me"]); s = ["--session", "s-1"] * (r.random() < .5); w = ["--answer", r.choice(["yes, do that", "undo that"])] * (r.random() < .5)
        return ("", "command", *r.choice([(["note", t, "--ok", *s, *w], fact(r, u))] * 4 + [(["note", t, "--remove", r.choice(["u1", "u2", "goes"]), "--ok", *s, *w], ""), (["note", t, "--replace", "u1", "--ok", *s, *w], fact(r, u)), (["note", t], f"the password: {tw.V32}"), (["undo", *s, *w], ""), (["history", "5"], ""), (["pause", "s-1"], ""), (["resume", "s-1"], "")]))
    if k < .58:
        e = r.choice(["SessionStart 0", "SessionStart 1", "SessionStart 1", "UserPromptSubmit", "UserPromptSubmit", "Stop", "SubagentStart", "PostToolUseFailure", "PreCompact"] + ["PreToolUse"] * 9); d = {"session_id": sid, "transcript_path": "@H/.claude/projects/-p/s-1.jsonl", "cwd": P, "hook_event_name": e.split()[0]}
        if e == "PreToolUse":
            guard = r.choice(GUARDS)
            if r.random() < .5: return ("Claude Code", e, guard, r.choice(CASES)[2].encode())
            d.update(r.choice([{"tool_name": "Write", "tool_input": {"file_path": path, "content": text}}, {"tool_name": "Edit", "tool_input": {"file_path": path, "old_string": "u1", "new_string": text}}, {"tool_name": r.choice(["Bash", "PowerShell"]), "tool_input": {"command": r.choice([f"echo '{text}' >> {path}", f"rm {path}", f"cat {path}", "ls"])}}]))
        elif e == "UserPromptSubmit": d["prompt"] = r.choice(["run the tests", "remember that we deploy on friday", "yes", "<task-notification> done", text])
        elif e == "PostToolUseFailure": d.update(tool_name="Bash", error="exit 1")
        else: d["source"] = r.choice(["startup", "resume", "clear", "compact"])
        return ("Claude Code", e, guard if e == "PreToolUse" else CLAUDE[e], spoil(r, packed(**d)))
    if PART == "bash":
        app = r.choice(["codex", "copilot"])
        if k < .7: return ("", "command", ["agents", r.choice(["on", "on", "save", "save", "off", "status"]), app], "")
        if k < .75: return (app.title(), "save", ["save", app, r.choice(["portkey", "grafana", "about-me"])], fact(r, u))
        return start_of(app, r, sid, P, r.choice(["startup"] * 3 + ["new", "new", "clear", "resume", "compact"]))
    if k < .75: return ("Copilot", "start", START, spoil(r, packed(**r.choice([{"sessionId": sid, "cwd": P, "source": "new", "initialPrompt": "hello"}] * 3 + [{"hook_event_name": "SessionStart", "session_id": sid, "cwd": P, "source": "new"}]))))
    if r.random() < .4: return ("Copilot", "guard", GUARD, packed(**r.choice(SAME)[2]))
    patch = f"*** Begin Patch\n*** Update File: {path}\n@@\n" + "\n".join(r.choice("+-+ ") + x for x in text.split("\n")) + "\n*** End Patch\n"
    n, x = r.choice([("create", {"path": path, "file_text": text}), ("edit", {"path": path, "old_str": "u1", "new_str": text}), ("apply_patch", {"input": patch}), ("apply_patch", patch), ("powershell", {"command": f"'{text}' | Add-Content {path}"}), ("write_powershell", {"shellId": "1", "input": f"Remove-Item {path}"}), ("create", json.dumps({"path": path, "file_text": text}))])
    old = {"hook_event_name": "PreToolUse", "session_id": sid, "cwd": P, "tool_name": r.choice(["create_file", "run_in_terminal", "replace_string_in_file"]), "tool_input": {"filePath": path, "content": text, "explanation": text}}      # the older kind of session
    return ("Copilot", "guard", GUARD, spoil(r, packed(**r.choice([{"sessionId": sid, "timestamp": 1797910429666, "cwd": P, "toolCallId": "c", "toolName": n, "toolArgs": x}] * 4 + [old]))))
def start_of(app, r, sid="s-1", P="@P", source="startup"): return (app.title(), "start", app, (spoil(r, packed(session_id=sid, sessionId=sid, cwd=P, source=source)) if r else packed(session_id=sid, sessionId=sid, cwd=P, source=source)))
def opening(s):      # what is not left to chance: first sessions, and in bash three starts in both apps, right after they are switched on
    begin = ("Claude Code", "SessionStart 1", CLAUDE["SessionStart 1"], packed(session_id="s-1", cwd="@P", source="startup", hook_event_name="SessionStart"))
    if s < 2: return [begin if s or PART == "bash" else ("Copilot", "start", START, packed(sessionId="s-1", cwd="@P", source="new"))]
    return [x for app in ("codex", "copilot") for x in (("", "command", ["agents", "on", app], ""), *(start_of(app, None, n) for n in ("s-1", "s-2", "s-3")))] if PART == "bash" else []
def run(sh, ev, home, proj, plug):
    app, kind, what, i = ev; raw = (i if isinstance(i, bytes) else i.encode()).replace(b"@H", home.as_posix().encode()).replace(b"@P", proj.as_posix().encode())
    if sh != "bash":
        if app == "Copilot": return tc.hook(sh, what, raw, tc.env_for(home, plug))[:3]
        if app: return tw.start(sh, re.sub(r"\$\{(CLAUDE_\w+)\}", r"${env:\1}", what) + "\n; if (-not $?) { if ($LASTEXITCODE -eq 2) { exit 2 } }", raw, tw.env_for(home, plug), proj)      # as test_windows.hook does, with the input as bytes
        return tw.si(sh, plug, tw.env_for(home, plug), proj, *what, facts=i or None)
    env = {k: v for k, v in tw.env_for(home, plug, HOME=str(home)).items() if k not in ("CODEX_HOME", "COPILOT_HOME")}; c = [tg.BASH, (plug / "hooks/si.sh").as_posix(), *what] if isinstance(what, list) else [tg.BASH, "-c", what]
    if kind == "save": c = [tg.BASH, (home / ".claude/self-improve/agent-notes.sh").as_posix(), *what]
    if kind == "start":      # the command that the app's own hook file has now
        try: d = json.loads((home / (".codex/hooks.json" if what == "codex" else ".copilot/hooks/self-improve.json")).read_text(encoding="utf-8"))["hooks"]; h = d["SessionStart"][0]["hooks"][0] if what == "codex" else d["sessionStart"][0]
        except (OSError, KeyError, ValueError): return "no hook", "", ""
        c = [tw.SHELLS["7"], "-NoProfile", "-Command", h["powershell"]] if "powershell" in h else [tg.BASH, "-c", h.get("command") or h["bash"]]
    q = subprocess.run(c, input=raw, capture_output=True, env=env, cwd=proj, timeout=120)
    return q.returncode, q.stdout.decode("utf-8", "replace").replace("\r\n", "\n"), q.stderr.decode("utf-8", "replace")
def life(sh, s):
    r = random.Random(f"{SEED} {sh} {s}"); texts = tw.texts(r.randrange(10 ** 6), 60); events = opening(s); events += [draw(r, u, texts) for u in range(EVENTS - len(events))]; seed = r.random(); place = TOP / f"{sh} {s}"; plug = place / "plugin"; seen = {}; late = 0
    gone = r.choice(["copilot.ps1", "find-secret.ps1", "own.ps1"]) if s % 6 == 5 and sh != "bash" else ""      # every sixth plugin has lost a file, as a virus scanner may take one away
    for arm in "rv":
        gone_with(place); shutil.copytree(ARMS[arm], plug)
        for f in plug.rglob("*"): os.utime(f, (BORN, BORN))
        for f in [f for f in plug.rglob("*.ps1") if f.name == gone]: f.unlink()
        home, proj = world(place, random.Random(seed), s < 2); seen[arm] = []
        if sh == "bash": tick(home, 0)
        for u, ev in enumerate(events):
            for again in range(5):      # a guard on a busy machine may say that it had no time: a refusal to be safe, no judgement of the text. Ask again
                x = run(sh, ev, home, proj, plug)
                if tc.LATE not in x[1] or again == 4: break
                late += 1
            seen[arm].append((x[0], clean(x[1]), x[2], state(home)))
            if sh == "bash": tick(home, u + 1)
    gone_with(place); return events, seen, late, gone
def compare(sh):
    n = collections.Counter({k: 0 for k in ("events", "same exit", "same output", "error text in both or none", "same files", "first sessions", "asked again, no time")}); kinds = collections.Counter(); odd = []
    with ThreadPoolExecutor(4) as pool: lives = list(pool.map(lambda s: life(sh, s), range(LIVES)))
    for s, (events, seen, late, gone) in enumerate(lives):
        n["asked again, no time"] += late; n["homes with a file gone"] += bool(gone)
        for u, (ev, x, y) in enumerate(zip(events, seen["r"], seen["v"])):
            k = f"{ev[0]} {ev[1]}".strip(); kinds[k] += 1; n["events"] += 1; same = [x[0] == y[0], x[1] == y[1], bool(x[2].strip()) == bool(y[2].strip()), x[3] == y[3]]
            for name, good in zip(("same exit", "same output", "error text in both or none", "same files"), same): n[name] += good
            n["with an error text"] += bool(x[2].strip()); n["error text to the letter"] += x[2] == y[2]; n["changed a file"] += u > 0 and x[3] != seen["r"][u - 1][3]
            if k in ("Claude Code PreToolUse", "Copilot guard"): kinds[k + (": refused" if '"deny"' in x[1] else ": let through")] += 1
            if ev[1] == "start" and re.search(r"- \[[\w-]+\] .*?, told by user", x[1]): kinds[k + ": with notes"] += 1
            n["first sessions"] += "first session since the plugin was installed" in x[1]
            if not all(same) and len(odd) < 6: odd.append([s, u, k, same, gone, [f for f in {**x[3], **y[3]} if x[3].get(f) != y[3].get(f)][:3]])
    say("the same", shell=sh, **n, kinds=dict(sorted(kinds.items())), first_differences=odd)
def timed(sh):
    home, proj = world(TOP / f"time {sh}", random.Random(3)); (home / ".claude/self-improve/settings.md").write_bytes(b"mode: auto\n"); note = (home / ".claude/rules/x.md").as_posix(); J = lambda **k: packed(session_id="s-1", sessionId="s-1", cwd="@P", **k)
    D = {"Copilot start": ("Copilot", "", START, J(source="new")), "Copilot guard, another file": ("Copilot", "", GUARD, J(toolName="create", toolArgs={"path": "a.txt", "file_text": "x"})), "Copilot guard, a note": ("Copilot", "", GUARD, J(toolName="create", toolArgs={"path": note, "file_text": "- a fact"})),
         "Claude Code session start": ("Claude Code", "", CLAUDE["SessionStart 1"], J(source="startup")), "Claude Code request": ("Claude Code", "", CLAUDE["UserPromptSubmit"], J(prompt="run the tests")), "Claude Code guard, a note": ("Claude Code", "", CLAUDE["PreToolUse"], J(tool_name="Write", tool_input={"file_path": note, "content": "- a fact"}))}
    for k, ev in D.items():
        d = []; base = []
        for i in range(22):
            took = {}
            for arm in ("rv" if i % 2 else "vr"): t0 = time.perf_counter(); run(sh, ev, home, proj, ARMS[arm]); took[arm] = time.perf_counter() - t0
            if i: d.append(took["v"] - took["r"]); base.append(took["r"])      # the first pair only warms up
        say("time", shell=sh, what=k, pairs=len(d), **{"r, ms": round(1000 * statistics.median(base)), "v less r, ms": round(1000 * statistics.median(d), 1)})
for sh in (["5.1", "7"] if PART == "ps" else ["bash"]):
    compare(sh)
    if PART == "ps": timed(sh)
gone_with(TOP)
