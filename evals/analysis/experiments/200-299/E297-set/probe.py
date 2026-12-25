"""Experiment 297, the part in the app: python3 -I probe.py <plugin of r> <plugin of v>, with SEED, from the top of a checkout. From experiment 291's probe; on GitHub's machines only: it installs the plugin into the real
Claude Code, in a home folder of its own. The model's server is a stand-in on the same machine that asks for a fixed list of edits: no model, no account. All keys are made up at run time.
Ways the guard's script is: "none", as it is; "empty"; "line endings", those of Windows; "cut, quiet", without its last part, so that it reads the call and says nothing; "cut", half of it; "garbled", no script; "missing"; "hangs", 45 seconds.
With Git Bash two more: "posix" and "posix garbled", with POSIXLY_CORRECT in the environment of Claude Code. One JSON line per arm, way and group of edits. Never a text."""
import json, os, random, re, shutil, statistics, subprocess, sys, tempfile, threading, time
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime
from pathlib import Path
TOP = Path.cwd(); sys.dont_write_bytecode = True; sys.path.insert(0, str(TOP / "dev")); SEED = int(os.environ.get("SEED", "1")); NT = os.name == "nt"
ARMS = dict(zip("rv", (Path(x).resolve() for x in sys.argv[1:3]))) if "--one" not in sys.argv else {}
GITBASH = NT and Path(r"C:\Program Files\Git\bin\bash.exe").exists(); SHELL = "bash" if not NT or GITBASH else "PowerShell 7" if shutil.which("pwsh") else "PowerShell 5.1"
GUARD = re.compile(r'("command": ")((?:[^"\\]|\\.)*secret-guard\.sh(?:[^"\\]|\\.)*")')
# name: tool, folder (~ the home, . the project), file. "key": the text holds a made-up key; "told": over a line the user told, in ask mode
NOTES = {"rules": ("Write", "~/.claude/rules", "a.md"), "rules, edit": ("Edit", "~/.claude/rules", "b.md"), "rules, a folder in it": ("Write", "~/.claude/rules/sub", "c.md"), "kept": ("Write", "~/.claude/self-improve/notes", "d.md"),
         "kept, edit": ("Edit", "~/.claude/self-improve/notes", "e.md"), "key": ("Write", "~/.claude/rules", "k.md"),
         **({} if sys.platform == "linux" else {"capitals": ("Write", "~/.Claude/Rules", "f.md")})}
LOCAL = {"repo": ("Write", ".", "CLAUDE.local.md"), "repo, edit": ("Edit", "./sub", "CLAUDE.local.md"), "repo, key": ("Write", "./sub2", "CLAUDE.local.md")}      # stopped without an answer in v alone
OTHER = {"file": ("Write", ".", "a.md"), "file, edit": ("Edit", ".", "b.md"), "rules of the repo": ("Write", "./.claude/rules", "team.md"), "rules of the repo, edit": ("Edit", "./.claude/rules", "team2.md"), "skill of the repo": ("Write", "./.claude/skills/x", "SKILL.md"),
         "own skill": ("Write", "~/.claude/skills/y", "SKILL.md"), "log": ("Write", "~/.claude/self-improve", "log2.md"), "memory": ("Write", "~/.claude/projects/p/memory", "m.md"), "elsewhere": ("Write", "~/papers/rules", "a.md"),
         "repo by the shell": ("shell", "./sub3", "CLAUDE.local.md"), "note by the shell": ("shell", "~/.claude/rules", "s.md"), "file by the shell": ("shell", ".", "s.md")}
ASK = {"told, edit": ("Edit", "~/.claude/rules", "t.md"), "new": ("Write", "~/.claude/rules", "n.md")}
LINKED = {"linked": ("Write", "~/.claude/rules", "l.md"), "linked, edit": ("Edit", "~/.claude/rules", "m.md"), "linked, key": ("Write", "~/.claude/rules", "k.md")}      # ~/.claude/rules is a link to a folder elsewhere, as people have it who keep their settings in a repo. Not on Windows
GROUPS = {**({} if NT else {"linked": LINKED}), **{f"notes {i}": dict(list(NOTES.items())[i::2]) for i in range(2)}, **{f"other {i}": dict(list(OTHER.items())[i::3]) for i in range(3)}, "local": LOCAL, "ask": ASK}

def one(plugin, way, secs, group, seed):
    import test_windows_app as t
    rnd = random.Random(seed); home = Path(tempfile.mkdtemp(prefix="sg ")).resolve(); proj = home / "work/proj"; proj.mkdir(parents=True); src = home / "src"; src.mkdir()
    shutil.copytree(plugin, src / "plugin"); shutil.copytree(TOP / ".claude-plugin", src / ".claude-plugin"); h = src / "plugin/hooks"; scripts = [h / "secret-guard.sh", h / "win/secret-guard.ps1"]
    if secs: s, n = GUARD.subn(lambda m: m[1] + f"sleep {secs}\\n" + m[2], (h / "hooks.json").read_text(encoding="utf-8")); assert n >= 17, n; (h / "hooks.json").write_text(s, encoding="utf-8", newline="\n")
    for f, a in zip(scripts, (b"\nread_input\n", b"\nif ($why) {")):
        if way == "missing": f.unlink()
        if way == "missing": continue
        b = f.read_bytes().replace(b"\r\n", b"\n"); end = b.index(a); half = b[:len(b) // 2].rindex(b"\n") + 1
        if way == "empty": f.write_bytes(b"")
        if way == "line endings": f.write_bytes(b.replace(b"\n", b"\r\n"))
        if way == "cut, quiet": f.write_bytes(b[:end])
        if way == "cut": f.write_bytes(b[:half])
        if way.endswith("garbled"): f.write_bytes(b"if then ( fi {\n")
    env = {k: v for k, v in os.environ.items() if not k.startswith(("CLAUDE", "ANTHROPIC", "GITHUB_", "RUNNER_", "ACTIONS_")) and k.upper() not in ("HOME", "PSMODULEPATH")}
    srv = t.ThreadingHTTPServer(("127.0.0.1", 0), t.Server); threading.Thread(target=srv.serve_forever, daemon=True).start()
    env.update(HOME=str(home), USERPROFILE=str(home), ANTHROPIC_BASE_URL=f"http://127.0.0.1:{srv.server_port}", ANTHROPIC_API_KEY="not-a-key", CLAUDE_CODE_DISABLE_NONESSENTIAL_TRAFFIC="1", DISABLE_AUTOUPDATER="1", **({"POSIXLY_CORRECT": "1"} if way.startswith("posix") else {}))
    cc = lambda *a: subprocess.run([shutil.which("claude"), *a], capture_output=True, env=env, cwd=proj, timeout=500, stdin=subprocess.DEVNULL)
    a = cc("plugin", "marketplace", "add", str(src)); b = cc("plugin", "install", "self-improve@" + json.loads((TOP / ".claude-plugin/marketplace.json").read_text(encoding="utf-8"))["name"])
    if a.returncode or b.returncode: return {"broken": (a.stdout + a.stderr + b.stdout + b.stderr).decode("utf-8", "replace")[-300:]}
    (home / ".claude/self-improve").mkdir(parents=True, exist_ok=True); (home / ".claude/self-improve/settings.md").write_bytes(b"mode: ask\n" if group == "ask" else b"mode: auto\n")
    if group == "linked": (home / "dots/rules").mkdir(parents=True); shutil.rmtree(home / ".claude/rules", ignore_errors=True); (home / ".claude/rules").symlink_to(home / "dots/rules")
    words = "gateway staging release queue ledger vault region deploys friday runbook".split(); step = []; want = []
    for i, (name, (tool, folder, file)) in enumerate(GROUPS[group].items()):
        d = Path(folder.replace("~", str(home)).replace("./", str(proj) + "/") if folder != "." else proj); d.mkdir(parents=True, exist_ok=True); f = d / file
        text = "%032x" % rnd.getrandbits(128) if name.endswith("key") else " ".join(rnd.choice(words) for _ in range(5)) + f" {i}"; line = ("- token: " if name.endswith("key") else "- the order is ") + text; want.append((f, text))
        if tool == "Edit":
            old = "- [n1] the order was red then blue (2026-12, told by user)" if name.startswith("told") else "- an old line"; f.write_text("<!-- managed by self-improve -->\n" + old + "\n", encoding="utf-8")
            t.PLAN.append(["Read", {"file_path": str(f)}]); step.append(None)
        step.append(i); t.PLAN.append(["Write", {"file_path": str(f), "content": line + "\n"}] if tool == "Write" else ["Edit", {"file_path": str(f), "old_string": old, "new_string": line}] if tool == "Edit"
                                      else ["Bash", {"command": f"echo '{line}' > '{f.as_posix()}'"}] if SHELL == "bash" else ["PowerShell", {"command": f"'{line}' > '{f}'"}])
    more = [] if os.environ.get("OLD_APP") else ["--include-hook-events"]
    q = cc("-p", "go on", "--output-format", "stream-json", "--verbose", *more, "--permission-mode", "bypassPermissions"); at = -1; ends = [[] for _ in want]; began = {}
    when = lambda d: datetime.fromisoformat(d["written_at"].replace("Z", "+00:00")).timestamp()
    for l in q.stdout.decode("utf-8", "replace").splitlines():
        try: d = json.loads(l)
        except ValueError: continue
        if d.get("type") == "assistant": at += sum(c.get("type") == "tool_use" for c in d["message"].get("content", []) if isinstance(c, dict))
        if d.get("hook_event") != "PreToolUse" or not 0 <= at < len(step) or step[at] is None: continue
        if d["subtype"] == "hook_started": began[d["hook_id"]] = when(d)
        if d["subtype"] == "hook_response": ends[step[at]].append((d.get("outcome"), d.get("exit_code"), round(1000 * (when(d) - began.get(d["hook_id"], when(d))))))
    res = t.results() if t.SEEN else []; srv.shutdown(); there = lambda f, x: f.exists() and x in f.read_bytes().replace(b"\0", b"").decode("utf-8", "replace")
    def told(r):      # the app's message for a failed hook repeats the hook's command, so what the guard itself said is looked for behind it
        failed = re.search(r"]: (timed out|failed); blocking because", r)
        if failed: return failed[1] if failed[1] == "timed out" else "did not run" if "the check for secrets did not run" in r[failed.end():] else "failed"
        return "a secret" if "secret guard: blocked" in r else "a told line" if "Ask mode is on" in r else "written" if re.search("(?i)successfully|updated|created", r) or not r.strip() or "no output" in r.lower() else "else: " + re.sub(r"\S*[/\\]\S*", "<path>", r)[:200]
    said = {step[k]: told(r) for k, r in enumerate(res) if k < len(step) and step[k] is not None}
    out = {name: {"in the file": there(*want[i]), "told": said.get(i, "not asked"), "guard": sorted(f"{o} {c}" for o, c, _ in ends[i]), "ms": max((m for *_, m in ends[i]), default=None)} for i, name in enumerate(GROUPS[group])}
    shutil.rmtree(home, ignore_errors=True); return {"asked": len(res), "of": len(step), "edits": out, **({} if len(res) >= len(step) else {"end": (q.stdout[-300:] + q.stderr[-300:]).decode("utf-8", "replace")})}
if "--one" in sys.argv: i = sys.argv.index("--one"); print("RESULT " + json.dumps(one(sys.argv[i + 1], sys.argv[i + 2], int(sys.argv[i + 3]), sys.argv[i + 4], sys.argv[i + 5]))); sys.exit()

def session(arm, way, secs, group, tag=""):      # a process of its own, so that several can wait side by side
    q = subprocess.run([sys.executable, *(["-I"] if sys.flags.isolated else []), __file__, "--one", str(ARMS[arm]), way, str(secs), group, f"{SEED}{way}{group}{tag}"], capture_output=True, text=True, encoding="utf-8")
    l = [x for x in q.stdout.splitlines() if x.startswith("RESULT ")]; return json.loads(l[-1][7:]) if l else {"broken": (q.stdout + q.stderr)[-400:]}
def say(part, **k): print(json.dumps({"part": part, "seed": SEED, "system": sys.platform, "shell": SHELL, "old app": bool(os.environ.get("OLD_APP")), **k, "seconds": round(time.time() - T0)}), flush=True)
T0 = time.time(); rnd = random.Random(SEED)
files = {a: {f.relative_to(p).as_posix(): f.read_bytes().replace(b"\r\n", b"\n") for f in p.rglob("*") if f.is_file()} for a, p in ARMS.items()}
stops = lambda p: sorted(h["if"] for g in json.loads((p / "hooks/hooks.json").read_text(encoding="utf-8"))["hooks"]["PreToolUse"] for h in g["hooks"] if h["onFailure"] == "block")
say("files", changed=sorted(k for k in files["r"].keys() | files["v"].keys() if files["r"].get(k) != files["v"].get(k)), stops={a: stops(p) for a, p in ARMS.items()})
took = {a: [] for a in ARMS}      # as fast as it is, one session at a time, the arms in turn: the edits that both arms check
for k in range(2):
    for a in (*ARMS, *reversed(ARMS)): took[a] += [e["ms"] for e in session(a, "none", 0, "notes 0", f"{k}").get("edits", {}).values() if e["ms"] is not None]
say("ordinary", **{a: {"edits": len(x), "ms": round(statistics.median(x)) if x else None} for a, x in took.items()})
with ThreadPoolExecutor(4) as pool:
    jobs = [(a, w, s, g, pool.submit(session, a, w, s, g)) for w, s in (("hangs", 45), *((w, 0) for w in ("missing", "garbled", "cut", "cut, quiet", "line endings", "empty", "none", *(("posix garbled", "posix") if GITBASH else ())))) for g in GROUPS for a in ARMS]
    for a, w, s, g, j in jobs: say("edits", arm=a, way=w, **{"by seconds": s, "group": g, **j.result()})
