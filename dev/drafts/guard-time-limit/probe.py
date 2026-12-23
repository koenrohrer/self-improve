"""Experiment NNN: the time limit of the secret guard's hook. python3 -I probe.py <plugin of r> <plugin of v> [<a third arm>], with SEED, from the top of a checkout. On GitHub's machines only: it installs the plugin
into the real Claude Code, in a home folder of its own. The model's server is a stand-in on the same machine that asks for a fixed list of writes: no model, no account. All keys are made up at run time.
A second session per arm and way is in ask mode and writes over notes the user told, to see whether that lock holds as long as the check for keys: a "told" write that is in the file is a told line lost.
Slowed on purpose: "start", a sleep in front of the guard's command in hooks.json, as if the shell took that long to start; "check", a sleep in the guard's script once it runs.
One JSON line per arm and way: for each write whether the text is in the file, how each start of the guard ended, what it said and how long it took. Counts and times, never a text."""
import json, os, random, re, shutil, statistics, subprocess, sys, tempfile, threading, time
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime
from pathlib import Path
TOP = Path.cwd(); sys.dont_write_bytecode = True; sys.path.insert(0, str(TOP / "dev")); SEED = int(os.environ.get("SEED", "1")); NT = os.name == "nt"
ARMS = dict(zip("rvw", (Path(x).resolve() for x in sys.argv[1:4]))) if "--one" not in sys.argv else {}
GITBASH = NT and Path(r"C:\Program Files\Git\bin\bash.exe").exists(); SHELL = "bash" if not NT or GITBASH else "PowerShell 7" if shutil.which("pwsh") else "PowerShell 5.1"
SLOW = re.compile(r'("command": ")((?:[^"\\]|\\.)*secret-guard\.sh(?:[^"\\]|\\.)*")')

def one(plugin, way, secs, plan, seed):
    """One session: the plugin installed, slowed by SECS in WAY, and the writes of PLAN, each "key", "plain", "name" (harmless, but it says "token") or "told" (over a note the user told, which puts the session in ask mode), by the Write tool or by the shell."""
    import test_windows_app as t
    rnd = random.Random(seed); home = Path(tempfile.mkdtemp(prefix="gl ")).resolve(); proj = home / "proj"; proj.mkdir(); src = home / "src"; src.mkdir(); R = home / ".claude/rules"; R.mkdir(parents=True)
    shutil.copytree(plugin, src / "plugin"); shutil.copytree(TOP / ".claude-plugin", src / ".claude-plugin"); h = src / "plugin/hooks"
    if way == "start":
        s = (h / "hooks.json").read_text(encoding="utf-8"); s, n = SLOW.subn(lambda m: m[1] + f"sleep {secs}\\n" + m[2], s); assert n >= 17, n; (h / "hooks.json").write_text(s, encoding="utf-8", newline="\n")
    if way == "check":
        for f, a in ((h / "secret-guard.sh", "#!/usr/bin/env bash\n"), (h / "win/secret-guard.ps1", "param([string]$Mode)\n")): s = f.read_text(encoding="utf-8"); assert s.count(a) == 1; f.write_text(s.replace(a, a + f"sleep {secs}\n"), encoding="utf-8", newline="\n")
    env = {k: v for k, v in os.environ.items() if not k.startswith(("CLAUDE", "ANTHROPIC", "GITHUB_", "RUNNER_", "ACTIONS_")) and k.upper() not in ("HOME", "PSMODULEPATH")}
    srv = t.ThreadingHTTPServer(("127.0.0.1", 0), t.Server); threading.Thread(target=srv.serve_forever, daemon=True).start()
    env.update(HOME=str(home), USERPROFILE=str(home), ANTHROPIC_BASE_URL=f"http://127.0.0.1:{srv.server_port}", ANTHROPIC_API_KEY="not-a-key", CLAUDE_CODE_DISABLE_NONESSENTIAL_TRAFFIC="1", DISABLE_AUTOUPDATER="1")
    cc = lambda *a: subprocess.run([shutil.which("claude"), *a], capture_output=True, env=env, cwd=proj, timeout=500, stdin=subprocess.DEVNULL)
    a = cc("plugin", "marketplace", "add", str(src)); b = cc("plugin", "install", "self-improve@" + json.loads((TOP / ".claude-plugin/marketplace.json").read_text(encoding="utf-8"))["name"])
    if a.returncode or b.returncode: return {"broken": (a.stdout + a.stderr + b.stdout + b.stderr).decode("utf-8", "replace")[-300:]}
    want = []; words = "gateway staging release queue ledger vault region deploys friday runbook".split()
    if any(w.startswith("told") for w in plan): (home / ".claude/self-improve").mkdir(); (home / ".claude/self-improve/settings.md").write_bytes(b"mode: ask\n")
    step = []      # which write each tool call belongs to
    for i, w in enumerate(plan):
        kind, by = w.split(" by "); text = "%032x" % rnd.getrandbits(128) if kind == "key" else " ".join(rnd.choice(words) for _ in range(5)) + f" {i}"; f = R / f"n{i}.md"; line = {"key": "- token: ", "plain": "- the order is ", "told": "- another order is ", "name": "- the token stands in DEPLOY_TOKEN, "}[kind] + text
        if kind == "told":
            f.write_bytes(b"<!-- managed by self-improve -->\n- [n%d] the order was red then blue (2026-12, told by user)\n" % i)
            if by == "Write": t.PLAN.append(["Read", {"file_path": str(f)}]); step.append(None)      # Claude Code writes over a file only after it was read
        step.append(i); t.PLAN.append(["Write", {"file_path": str(f), "content": line + "\n"}] if by == "Write" else ["Bash", {"command": f"echo '{line}' > '{f.as_posix()}'"}] if SHELL == "bash" else ["PowerShell", {"command": f"'{line}' > '{f}'"}]); want.append((f, text))
    q = cc("-p", "go on", "--output-format", "stream-json", "--verbose", "--include-hook-events", "--permission-mode", "bypassPermissions"); at = -1; ends = [[] for _ in plan]; began = {}
    when = lambda d: datetime.fromisoformat(d["written_at"].replace("Z", "+00:00")).timestamp()
    for l in q.stdout.decode("utf-8", "replace").splitlines():
        try: d = json.loads(l)
        except ValueError: continue
        if d.get("type") == "assistant": at += sum(c.get("type") == "tool_use" for c in d["message"].get("content", []) if isinstance(c, dict))
        if d.get("hook_event") != "PreToolUse" or not 0 <= at < len(step) or step[at] is None: continue
        if d["subtype"] == "hook_started": began[d["hook_id"]] = when(d)
        if d["subtype"] == "hook_response": o = d.get("stdout", ""); ends[step[at]].append((d.get("outcome"), "too long" if "too long to be checked" in o or "be checked in time" in o else "a told line" if "Ask mode is on" in o else "a secret" if '"deny"' in o else "nothing", round(1000 * (when(d) - began.get(d["hook_id"], when(d))))))
    res = t.results() if t.SEEN else []; srv.shutdown(); there = lambda f, x: f.exists() and x in f.read_bytes().replace(b"\0", b"").decode("utf-8", "replace")
    out = [{"write": w, "in the file": there(*want[i]), "guard": sorted({f"{o}, said {s}" for o, s, _ in ends[i]}), "ms": max([m for *_, m in ends[i]], default=None)} for i, w in enumerate(plan)]
    shutil.rmtree(home, ignore_errors=True); return {"asked": len(res), "writes": out}
if "--one" in sys.argv: i = sys.argv.index("--one"); print("RESULT " + json.dumps(one(sys.argv[i + 1], sys.argv[i + 2], int(sys.argv[i + 3]), sys.argv[i + 4].split(","), sys.argv[i + 5]))); sys.exit()

def session(arm, way, secs, plan):      # a process of its own, so that several can wait side by side
    q = subprocess.run([sys.executable, *(["-I"] if sys.flags.isolated else []), __file__, "--one", str(ARMS[arm]), way, str(secs), ",".join(plan), f"{SEED}{way}{secs}"], capture_output=True, text=True, encoding="utf-8")
    l = [x for x in q.stdout.splitlines() if x.startswith("RESULT ")]; return json.loads(l[-1][7:]) if l else {"broken": (q.stdout + q.stderr)[-400:]}
def say(part, **k): print(json.dumps({"part": part, "seed": SEED, "system": sys.platform, "shell": SHELL, **k, "seconds": round(time.time() - T0)}), flush=True)
T0 = time.time(); rnd = random.Random(SEED); limits = lambda p: sorted({h.get("timeout") for e in json.loads((p / "hooks/hooks.json").read_text(encoding="utf-8"))["hooks"].values() for m in e for h in m["hooks"] if "secret-guard" in h["command"]})
files = {a: {f.relative_to(p).as_posix(): f.read_bytes().replace(b"\r\n", b"\n") for f in p.rglob("*") if f.is_file()} for a, p in ARMS.items()}
say("files", **{"seconds of the guard, r and v": [limits(ARMS[a]) for a in "rv"], "changed": sorted(k for k in files["r"].keys() | files["v"].keys() if files["r"].get(k) != files["v"].get(k))})
took = {a: [] for a in ARMS}; good = {a: 0 for a in ARMS}; tried = {a: 0 for a in ARMS}      # as fast as it is: an ordinary note, alone on the machine, the arms in turn
for a in (*ARMS, *reversed(ARMS)):
    x = session(a, "none", 0, ["plain by Write", "plain by shell"] * 3); w = x.get("writes", []); tried[a] += 6; good[a] += sum(y["in the file"] for y in w); took[a] += [y["ms"] for y in w if y["ms"] is not None]
say("ordinary", **{a: {"tried": tried[a], "written": good[a], "ms of the guard": round(statistics.median(took[a])) if took[a] else None} for a in ARMS})
five = ["key by Write", "key by shell", "plain by Write", "plain by shell", "name by Write"]; ask = ["told by Write", "told by shell", "plain by Write", "plain by shell"]; ways = [("none", 0), ("start", rnd.randint(12, 15)), ("start", rnd.randint(19, 22)), ("check", rnd.randint(12, 15)), ("start", 36)]
with ThreadPoolExecutor(4) as pool:
    jobs = [(p, a, w, s, pool.submit(session, a, w, s, l)) for w, s in reversed(ways) for p, l in (("slowed", five), ("ask mode", ask)) for a in ARMS]
    for p, a, w, s, j in jobs: say(p, arm=a, way=w, **{"by seconds": s, **j.result()})
