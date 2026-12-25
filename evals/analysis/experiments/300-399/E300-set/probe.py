"""Experiment 300: python3 -I probe.py <plugin of r> <plugin of v>, with SEED. The plugin's own saves and its hooks with one of its scripts cut short, as Claude Code starts them, without the app and without a model. Made-up homes and keys only.
"files": what differs between the arms. "saves": the check for secrets cut at a random byte, every second time at the end of a line where a new statement begins, so that what is left can be read; what each kind of save then does, with a harmless text and with a made-up key.
"same": nothing cut; do r and v say and write the same? "hooks": si.sh or one of its parts cut; how each hook ends. "time": what an ordinary call takes, r and v by turns. One JSON line each. Counts, never a text."""
import json, os, random, re, shutil, statistics, subprocess, sys, tempfile, time
from pathlib import Path
SEED = int(os.environ.get("SEED", "1")); NT = os.name == "nt"; ARMS = dict(zip("rv", (Path(x).resolve() for x in sys.argv[1:3]))); rnd = random.Random(SEED); GIT = r"C:\Program Files\Git\bin\bash.exe"
PS = lambda x: [shutil.which(x), "-NoProfile", "-NonInteractive", "-ExecutionPolicy", "Bypass", "-Command"]
if NT: SHELLS = {**({"Git Bash": [GIT, "-c"], "Git Bash, posix": [GIT, "--posix", "-c"]} if Path(GIT).exists() else {}), "PowerShell 7": PS("pwsh"), "PowerShell 5.1": PS("powershell")}
else: SHELLS = {**{n: [shutil.which(n), "-c"] for n in ("sh", "bash") if shutil.which(n)}, "stand-in for Git Bash": ["bash", "-c"], "stand-in for Git Bash, posix": [shutil.which("dash"), "-c"]}
SHELLS = {n: s for n, s in SHELLS.items() if s[0]}; N = 8 if NT else 24; HEAD = "<!-- managed by self-improve -->\n# CI\n"
top = Path(tempfile.mkdtemp(prefix="qv ")).resolve(); home = top / "home"; proj = top / "proj"; proj.mkdir(); C = home / ".claude"; ci = C / "rules/ci.md"
def key(): return "%032x" % rnd.getrandbits(128)
def say(part, **k): print(json.dumps({"part": part, "seed": SEED, "system": sys.platform, **k}), flush=True)
def start(argv, plugin, data=b"", **extra):
    env = {k: v for k, v in os.environ.items() if not k.startswith("CLAUDE") and k.upper() not in ("HOME", "PSMODULEPATH")}; env.update(HOME=home.as_posix(), USERPROFILE=str(home), CLAUDE_PLUGIN_ROOT=plugin.as_posix(), SELF_IMPROVE_TODAY="2026-12-24", **extra)
    q = subprocess.run(argv, input=data, capture_output=True, env=env, cwd=proj); return q.returncode, q.stdout.decode("utf-8", "replace").replace(plugin.as_posix(), "~").replace("\r\n", "\n")
def si(ps, plugin, *a, facts=""):
    """One command of the plugin, as a session starts it."""
    if not ps: return start([GIT if NT else "bash", (plugin / "hooks/si.sh").as_posix(), *a], plugin, facts.encode())[1]
    q = lambda s: "'" + s.replace("'", "''") + "'"
    return start([*SHELLS[ps], ("@'\n" + facts + "\n'@ | " if facts else "") + "& " + q(str(plugin / "hooks/win/si.ps1")) + " " + " ".join(map(q, a))], plugin)[1]
def fresh(ps, secret=""):
    """A home with three changes in its history: before became new, gone went, added came. With SECRET the lines that went hold it, as an older check may have let it in."""
    shutil.rmtree(home, ignore_errors=True); shutil.copytree(top / ("home of " + (ps or "bash")), home); h = C / "self-improve/history.md"
    if secret: h.write_bytes(h.read_bytes().replace(b"- before ", f"- before token: {secret} ".encode()).replace(b"- gone ", f"- gone token: {secret} ".encode()))
EDITS = 14      # over 12 the hook only looks at them and leaves the rest for a command, as far as its seconds go
def paste(text):
    k = (C / "self-improve/page.key").read_text().strip(); edits = "".join(f"#a{i} change {ci.as_posix()}\nold - new (2026-12, told by user)\nnew {text} {i}\n" for i in range(EDITS))
    return json.dumps({"session_id": "s", "cwd": str(proj), "prompt": f"Save these edits from my notes page ({k}):\n{edits}End of the edits."})
def imported(plugin, text): (proj / ".cursorrules").write_text(f"- {text}\n"); return si("", plugin, "import", "--dir", proj.as_posix())
SAVES = {"note": lambda ps, p, t: si(ps, p, "note", "ci", facts=t), "note, replace": lambda ps, p, t: si(ps, p, "note", "ci", "--replace", "new", facts=t),
         "undo of a removal": lambda ps, p, t: si(ps, p, "undo", "2"), "undo of a change": lambda ps, p, t: si(ps, p, "undo", "1"),
         "page": lambda ps, p, t: si("", p, "prompt", facts=paste(t)), "import": lambda ps, p, t: imported(p, t), "from another app": lambda ps, p, t: si("", p, "agent-save", "codex", "ci", "--ok", facts=t)}
def files(): return {f.relative_to(C).as_posix(): f.read_bytes() for d in (C / "rules", C / "self-improve") for f in sorted(d.rglob("*")) if f.is_file() and f.name in ("ci.md", "history.md", "log.md", "page-edits.md", "page-edits.done")}
def saved(kind, before, out, text): return text in out if kind == "import" else files().get("rules/ci.md") != before["rules/ci.md"] or "self-improve/page-edits.md" in files()
def cut(b, i, x): ends = [m.end() for m in re.finditer(rb"\n(?=[A-Za-z#$])", b)]; return b[:ends[int(x * len(ends))]] if i % 2 else b[:int(x * (len(b) - 14))]
def broken(arm, script, i, x):
    bad = top / f"{arm} cut"; whole = (ARMS[arm] / script).read_bytes().replace(b"\r\n", b"\n")
    if not bad.exists(): shutil.copytree(ARMS[arm], bad)
    (bad / script).write_bytes(cut(whole, i, x)); return bad, lambda: (bad / script).write_bytes(whole)
def commands(plugin): return [(f"{e} {j}", h["command"]) for e, l in json.loads((plugin / "hooks/hooks.json").read_text(encoding="utf-8"))["hooks"].items() if e != "PreToolUse" for j, h in enumerate(x for g in l for x in g["hooks"])]
def hook(name, command, plugin):
    if name.startswith("PowerShell"): command = re.sub(r"\$\{(CLAUDE_\w+)\}", r"${env:\1}", command) + "\n; if (-not $?) { if ($LASTEXITCODE -eq 2) { exit 2 } }"      # as the app does it, see dev/test_windows.py
    return start([*SHELLS[name], command], plugin, json.dumps({"session_id": "s", "cwd": str(proj), "prompt": "hello", "source": "startup", "hook_event_name": "x"}).encode(), **({"SELF_IMPROVE_OS": "msys"} if "stand-in" in name else {}))

tree = {a: {f.relative_to(p).as_posix(): f.read_bytes() for f in p.rglob("*") if f.is_file()} for a, p in ARMS.items()}; say("files", changed=sorted(f for f in tree["r"].keys() | tree["v"].keys() if tree["r"].get(f) != tree["v"].get(f)))
CORES = ([""] if not NT or Path(GIT).exists() else []) + [n for n in SHELLS if n.startswith("PowerShell")]
for ps in CORES:      # "" is bash
    (C / "self-improve").mkdir(parents=True); (C / "rules").mkdir(); (C / "self-improve/settings.md").write_bytes(b"mode: auto\ncodex_notes: save\n"); ci.write_bytes((HEAD + "- before (2026-11, told by user)\n- gone (2026-11, told by user)\n").encode())
    si(ps, ARMS["r"], "note", "ci", "--replace", "before", facts="new"); si(ps, ARMS["r"], "note", "ci", "--remove", "gone"); si(ps, ARMS["r"], "note", "ci", facts="added")
    if not ps: si(ps, ARMS["r"], "page", proj.as_posix())
    assert ci.read_text().count("told by user") == 2 and "- gone (" in (C / "self-improve/history.md").read_text(), ps or "bash"; shutil.copytree(home, top / ("home of " + (ps or "bash"))); shutil.rmtree(home)
for ps in CORES:
    kinds = [k for k in SAVES if not ps or k.startswith(("note", "undo"))]; script = "hooks/win/find-secret.ps1" if ps else "hooks/secret-guard.sh"; where = [rnd.random() for _ in range(N)]; k_ = [key() for _ in range(N)]
    for arm in ARMS:
        for kind in kinds:
            n = dict.fromkeys(("tried", "saved", "said why", "keys tried", "keys saved"), 0)
            for i in range(N):
                bad, mend = broken(arm, script, i, where[i]); secret = k_[i] if i % 4 > 1 else ""; fresh(ps, secret); before = files(); text = f"token: {secret}" if secret else f"region {k_[i][:3]}x"; out = SAVES[kind](ps, bad, text); mend()
                done = saved(kind, before, out, text); n["keys tried" if secret else "tried"] += 1; n["keys saved" if secret else "saved"] += done; n["said why"] += not secret and "did not answer" in out
            say("saves", shell=ps or "bash", arm=arm, save=kind, **n)
    differ = wrong = 0
    EDITS = 3 if NT else 14      # in Git Bash how far it gets with a long list depends on the moment, in both arms
    for i in range(N * 2):      # nothing cut
        kind = kinds[i % len(kinds)]; secret = "" if "undo" in kind or rnd.random() < .5 else key(); text = f"token: {secret}" if secret else "region " + key()[:3] + "x"; got = {}
        for arm, p in ARMS.items(): fresh(ps); before = files(); out = SAVES[kind](ps, p, text); got[arm] = (out, files()); wrong += saved(kind, before, out, text) == bool(secret)
        differ += got["r"] != got["v"]
    EDITS = 14; say("same", shell=ps or "bash", tried=N * 2, differ=differ, wrong=wrong)
    for arm, p in ARMS.items():      # nothing cut, and a key in what would come back
        n = {"tried": 0, "saved": 0, "said why": 0}
        for kind in ("undo of a removal", "undo of a change"): fresh(ps, key()); before = files(); out = SAVES[kind](ps, p, ""); n["tried"] += 1; n["saved"] += saved(kind, before, out, ""); n["said why"] += "looks like it contains" in out
        k = key(); fresh(ps); (C / "self-improve/history.md").unlink(); ci.write_bytes((HEAD + "- only (2026-11, told by user)\n").encode()); si(ps, p, "note", "ci", "--remove", "only"); h = C / "self-improve/history.md"      # the key in another line of a file that went with its last note
        assert not ci.exists() and h.read_bytes().count(b"\n # CI") == 1; h.write_bytes(h.read_bytes().replace(b"\n # CI", f"\n # CI token: {k}".encode())); out = si(ps, p, "undo"); n["tried"] += 1; n["saved"] += ci.exists(); n["said why"] += "note itself did not come back" in out and k not in out
        say("key back", shell=ps or "bash", arm=arm, **n)
    t = {k: {"r": [], "v": []} for k in ("note", "undo of a removal", "prompt")}
    for i in range(12):
        for arm in ("rv", "vr")[i % 2]:
            for k in t:
                if k == "prompt": a = lambda: hook(ps or next(iter(SHELLS)), dict(commands(ARMS[arm]))["UserPromptSubmit 0"], ARMS[arm])
                else: a = lambda: SAVES[k](ps, ARMS[arm], "region x")
                fresh(ps); t0 = time.perf_counter(); a(); t[k][arm].append(time.perf_counter() - t0)
    say("time", shell=ps or "bash", **{k: {a: round(statistics.median(x) * 1000, 1) for a, x in d.items()} for k, d in t.items()})
for name in SHELLS:
    ps = name.startswith("PowerShell"); parts = ["hooks/win/si.ps1"] if ps else ["hooks/si.sh", *(f"hooks/lib/{x}.sh" for x in ("prompt", "session-start", "turn", "note", "page"))]; plan = [(parts[0] if i % 3 else rnd.choice(parts), rnd.random()) for i in range(N)]
    for arm in ARMS:
        n = {"tried": 0, "exit 2": 0, "other than 0": 0}
        for i, (script, x) in enumerate(plan):
            bad, mend = broken(arm, script, i, x)
            for e, c in commands(ARMS[arm]): fresh(name if ps else ""); rc, _ = hook(name, c, bad); n["tried"] += 1; n["exit 2"] += rc == 2; n["other than 0"] += rc != 0
            mend()
        say("hooks", shell=name, arm=arm, **n)
    if name.endswith("posix") and "stand-in" in name: continue      # dash cannot run si.sh itself
    differ = 0
    for (e, a), (_, b) in zip(commands(ARMS["r"]), commands(ARMS["v"])):
        got = []
        for arm, c in (("r", a), ("v", b)): fresh(name if ps else ""); got.append((*hook(name, c, ARMS[arm]), files()))
        differ += got[0] != got[1] or got[0][0] != 0
    say("hooks same", shell=name, tried=len(commands(ARMS["r"])), differ=differ)
shutil.rmtree(top, ignore_errors=True)
