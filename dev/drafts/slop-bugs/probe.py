#!/usr/bin/env python3
"""Experiment 319: probe.py <plugin of r> <plugin of v> with SEED. The secret guard's two gaps, asked in the shells of this computer as the app asks. No model, made-up homes, made-up passwords.
It judges its conditions itself and ends with 1 when one does not hold. No text and no password is printed: a fault is named by its kind and number."""
import json, os, random, re, shutil, statistics, subprocess, sys, tempfile, time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
SEED = int(os.environ.get("SEED", "1")); rnd = random.Random(SEED); NT = os.name == "nt"; ARMS = dict(zip("rv", (Path(x).resolve() for x in sys.argv[1:3]))); N = 60
GIT = r"C:\Program Files\Git\bin\bash.exe"; PS = ["-NoProfile", "-NonInteractive", "-ExecutionPolicy", "Bypass", "-Command"]
SHELLS = {"Git Bash": [GIT, "-c"], "PowerShell 7": [shutil.which("pwsh"), *PS], "PowerShell 5.1": [shutil.which("powershell"), *PS]} if NT else {"bash": ["/bin/bash", "-c"]}
top = Path(tempfile.mkdtemp(prefix="slop ")).resolve(); homes = 0
def home(settings=None):
    global homes; homes += 1; h = top / f"h{homes}"; (h / ".claude/rules").mkdir(parents=True); (h / ".claude/self-improve").mkdir()
    if settings is not None: (h / ".claude/self-improve/settings.md").write_bytes(settings.encode())
    return h
def ask(shell, arm, h, text, tool="Write"):      # -> refused, allowed, late or no answer; and seconds
    p = ARMS[arm]; sh = "Bash" if shell in ("bash", "Git Bash") else "PowerShell"; name = {"Write": "Write(~/.claude/rules/**)", "Edit": "Edit(~/.claude/rules/**)"}.get(tool)
    groups = json.loads((p / "hooks/hooks.json").read_text(encoding="utf-8"))["hooks"]["PreToolUse"]
    c = next(x["command"] for g in groups for x in g["hooks"] if "secret-guard" in x["command"] and (x.get("if") == name if name else sh in g["matcher"].split("|")))
    if sh == "PowerShell": c = re.sub(r"\$\{(CLAUDE_\w+)\}", r"${env:\1}", c) + "\n; if (-not $?) { if ($LASTEXITCODE -eq 2) { exit 2 } }"      # as the app does it, see dev/test_windows.py
    f = str(h / ".claude/rules/a.md"); given = {"Write": {"file_path": f, "content": text}, "Edit": {"file_path": f, "old_string": "x", "new_string": text}}.get(tool) or {"command": text}
    env = {k: v for k, v in os.environ.items() if not k.startswith("CLAUDE") and k.upper() not in ("HOME", "PSMODULEPATH")}; env.update(HOME=h.as_posix(), USERPROFILE=str(h), CLAUDE_PLUGIN_ROOT=p.as_posix())
    t = time.perf_counter()
    q = subprocess.run([*SHELLS[shell], c], input=json.dumps({"session_id": "s", "cwd": str(h), "hook_event_name": "PreToolUse", "tool_name": tool if name else sh, "tool_input": given}).encode(), capture_output=True, env=env, cwd=h, timeout=90)
    o = q.stdout.decode("utf-8", "replace"); s = time.perf_counter() - t
    return ("no answer" if q.returncode not in (0, 2, 42) else "late" if "too long to be checked" in o else "refused" if '"deny"' in o else "allowed"), s
UP, LOW, DIG = "ABCDEFGHJKMNPQRSTUVWXYZ", "abcdefghjkmpqsuvwxyz", "23456789"
def piece(n): return "".join(rnd.choice(UP + LOW + DIG) for _ in range(n))
def password(x): return rnd.choice(UP) + rnd.choice(LOW) + rnd.choice(DIG) + piece(rnd.randint(1, 4)) + "\\" + x + rnd.choice(DIG) + piece(rnd.randint(5, 9))
FRAMES = ["DB password: {}", "- the wiki password is {} (2026-12, told by user)", "password: <{}>", "postgres://svc:{}@db.internal.example/x", "- Admin password:\n\n{}", "STAGING_PASSWORD={}"]
NAME = "gateway tools reports north runbook notes team vault keys readme backup".split()
def path():      # a Windows path whose folders begin with n, r or t
    return rnd.choice(["C:\\", "D:\\", "~\\", "$env:TEMP\\", ".claude\\", "src\\", "\\\\share\\"]) + "\\".join(rnd.choice("nrt") + rnd.choice(NAME) for _ in range(rnd.randint(1, 3))) + rnd.choice(["\\readme.md", "\\n8n.md", "\\t3.txt", ""])
HARMLESS = [lambda: f"the password file is {path()}", lambda: f"credentials: see {path()}", lambda: f"- the token for {rnd.choice(NAME)} is described in {path()}",
            lambda: f'print("password: {{pw}}\\n{rnd.choice(NAME)} {rnd.randint(1, 9)}")', lambda: f"printf 'password: %s\\n{rnd.randint(1, 9)} tries left'", lambda: f'echo -e "DB_PASSWORD=${{PW}}\\nDB_HOST={rnd.choice(NAME)}{rnd.randint(1, 9)}"',
            lambda: f"the pattern is ^\\w+\\t\\d{{{rnd.randint(1, 9)}}}\\n$ for a password line", lambda: f"- {rnd.choice(NAME)} splits on \\t and ends with \\r\\n; password: see the vault"]
def commands():
    k = "".join(rnd.choice("0123456789abcdef") for _ in range(32)); f = "~/.claude/rules/a.md"
    return [f"printf '{rnd.choice(NAME)}\\ntoken: {k}\\n' >> {f}", f"printf '{rnd.choice(NAME)}\\r\\n\\tpassword: see the vault\\n' >> {f}", f"echo 'the notes are in {path()}' >> {f}", f"printf 'a\\tb\\n' >> {f}"]
OFF = [("# secret_guard: off", 1), ("#secret_guard: off", 1), ("secret_guard: off\nsecret_guard: on", 1), ("- secret_guard: off\r\n- secret_guard: on\r\n", 1), ("mode: auto\n## secret_guard: off\n", 1),
       (None, 1), ("secret_guard: on", 1), ("secret_guard: off for now", 1), ("secret_guard: off", 0), ("secret_guard: off\r\n", 0), ("- secret_guard: off\n", 0), ("secret_guard: on\nsecret_guard: off", 0), ("secret_guard: off\n# secret_guard: on", 0), ("  secret_guard:off  ", 0)]
wrong = []
def hold(shell, what, good, told):
    print(("ok   " if good else "FAIL ") + f"{shell}: {what} | {told}", flush=True); good or wrong.append(what)
texts = [(rnd.choice("nrt"), i) for i in range(N)]; typed, twin = [], []
for x, i in texts:
    pw = password(x); fr = FRAMES[i % len(FRAMES)]; typed.append(fr.format(pw)); twin.append(fr.format(pw.replace("\\" + x, "\\q")))      # the twin: the same password with a sign that never was a line end
fine = [HARMLESS[i % len(HARMLESS)]() for i in range(4 * N)]; cmds = [c for _ in range(8) for c in commands()]; plain = home(); swit = [(home(s), want) for s, want in OFF]; key = "- Key is AKIA" + "".join(rnd.choice(UP + "234567") for _ in range(16))
small = "- " + " ".join(rnd.choice(NAME) for _ in range(12)); big = "\n".join("- " + " ".join(rnd.choice(NAME) for _ in range(12)) for _ in range(2600))
with ThreadPoolExecutor(max(2, os.cpu_count() or 2)) as ex:
    for sh in SHELLS:
        run = lambda jobs: [x[0] for x in ex.map(lambda j: ask(sh, *j), jobs)]; R = {}
        for a in ARMS:
            R[a, "off"] = run([(a, h, key) for h, _ in swit]); R[a, "typed"] = run([(a, plain, t, "Edit" if i % 3 == 2 else "Write") for i, t in enumerate(typed)]); R[a, "twin"] = run([(a, plain, t) for t in twin])
            R[a, "fine"] = run([(a, plain, t) for t in fine]); R[a, "cmds"] = run([(a, plain, t, "Bash") for t in cmds])
        want = ["refused" if w else "allowed" for _, w in swit]; bad = {a: [i for i, (x, y) in enumerate(zip(R[a, "off"], want)) if x != y] for a in ARMS}
        hold(sh, "1. the switch is read as the plugin's other settings are", not bad["v"] and bad["r"] == [0, 1, 2, 3, 4], f"wrong in r {bad['r']}, in v {bad['v']} of {len(OFF)}")
        both = [i for i in range(N) if R["v", "twin"][i] == "refused"]; got = {a: sum(R[a, "typed"][i] == "refused" for i in both) for a in ARMS}
        hold(sh, "2. a password with a typed pair is refused like its twin, in at least 95 of 100", len(both) >= N // 2 and got["v"] >= .95 * len(both) and got["v"] > got["r"], f"of {len(both)}: r {got['r']}, v {got['v']}")
        lost = [(k, i) for k in ("typed", "twin", "fine", "cmds") for i, x in enumerate(R["r", k]) if x == "refused" != R["v", k][i]]; hold(sh, "3. nothing that r refuses is let through", not lost, lost)
        more = [i % len(HARMLESS) for i in range(len(fine)) if R["r", "fine"][i] == "allowed" != R["v", "fine"][i]]; hold(sh, "4. at most 2 in 100 harmless lines are refused that r lets through", len(more) <= .02 * len(fine), f"{len(more)} of {len(fine)}, kinds {more}")
        hold(sh, "5. commands get the same answer", R["r", "cmds"] == R["v", "cmds"] and {"refused", "allowed"} <= set(R["r", "cmds"]), f"{R['r', 'cmds'].count('refused')} of {len(cmds)} refused")
        lame = [k for k, x in R.items() if {"no answer", "late"} & set(x)]; hold(sh, "every call was answered", not lame, lame)
for sh in SHELLS:      # by turns, one at a time, with the machine at rest
    took = {(a, w): [] for a in ARMS for w in ("small", "big")}
    for i in range(31):
        for a in ("rv" if i % 2 else "vr"):
            for w, t in (("small", small), ("big", big)):
                if w == "small" or i < 16: said, s = ask(sh, a, plain, t); took[a, w].append(s * 1000); said == "allowed" or wrong.append(said)
    m = {k: statistics.median(x[1:]) for k, x in took.items()}; told = ", ".join(f"{a} {w} {m[a, w]:.0f} ms" for w in ("small", "big") for a in "rv")
    limit = 5 if sh == "bash" else 15
    first = statistics.median(y - x for x, y in zip(took["r", "small"][1:], took["v", "small"][1:]))
    large = statistics.median(y / x for x, y in zip(took["r", "big"][1:], took["v", "big"][1:]))
    hold(sh, f"6. a small note takes at most {limit} ms longer, a clean one of 200 KB at most a tenth", first <= limit and large <= 1.1, told + f"; small, pair by pair {first:+.1f}, big {large:.2f} times; {len(big)} letters")
    if not sh.startswith("PowerShell"):      # the other hooks that changed run in bash
        own = {a: home() for a in ARMS}; [(h / "w").mkdir() for h in own.values()]; took = {(a, w): [] for a in ARMS for w in ("session-start", "prompt", "page-refresh")}
        def hook(a, w):      # each arm in a home of its own: the first to come does work there that the second would be spared
            h = own[a]
            env = {k: v for k, v in os.environ.items() if not k.startswith("CLAUDE") and k.upper() != "HOME"}; env.update(HOME=h.as_posix(), USERPROFILE=str(h), CLAUDE_PLUGIN_ROOT=ARMS[a].as_posix()); t = time.perf_counter()
            q = subprocess.run([SHELLS[sh][0], (ARMS[a] / "hooks/si.sh").as_posix(), w], input=json.dumps({"session_id": "s", "cwd": str(h / "w"), "prompt": "fix the failing test in the parser and run it again"}).encode(), capture_output=True, env=env, cwd=h / "w", timeout=90)
            if q.returncode or q.stderr: wrong.append(f"{w}: an error in {a}")
            return (time.perf_counter() - t) * 1000
        for i in range(61):
            for w in ("session-start", "prompt", "page-refresh"):
                for a in ("rv" if i % 2 else "vr"): took[a, w].append(hook(a, w))
        more = {w: statistics.median(y - x for x, y in zip(took["r", w][1:], took["v", w][1:])) for w in ("session-start", "prompt", "page-refresh")}      # pair by pair: a slow minute of the machine meets both
        hold(sh, f"7. the start of a session, a prompt and the end of a turn take at most {limit} ms longer", all(x <= limit for x in more.values()), ", ".join(f"{w} {statistics.median(took['r', w][1:]):.0f} ms, v {x:+.1f}" for w, x in more.items()))
shutil.rmtree(top, ignore_errors=True); print("experiment 319, seed", SEED, sys.platform, "FAILED: " + "; ".join(wrong) if wrong else "holds"); sys.exit(bool(wrong))
