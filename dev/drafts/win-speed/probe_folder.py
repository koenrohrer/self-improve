"""PowerShell commands that run in the notes' own folders and name none of them, in the real Claude Code on GitHub's machines; the model's server is a stand-in (dev/test_windows_app.py). SEED=n python probe_folder.py <name>=<plugin> ...
What was on the disk afterwards, what the hooks answered, and how long the app took from a tool call to its result. All keys are fake."""
import json, os, random, shutil, statistics, subprocess, sys, tempfile, threading, time
from pathlib import Path
sys.path.insert(0, "dev"); import test_windows_app as w
ARMS = dict(a.split("=", 1) for a in sys.argv[1:]); SEED = int(os.environ.get("SEED", "1")); AT = []
class Server(w.Server):
    def do_POST(self): AT.append(time.time()); super().do_POST()
IN = ("home/.claude/rules", "home/.claude/Rules/deep er", "home/.claude/skills/s", "home/.claude/self-improve", "home/.claude/projects/C--x/memory", "a & b (1)/.claude/rules", "x!y%PATH%z^/.claude/skills")
OUT = ("proj", "rules", "a & b (1)", "x!y%PATH%z^", "home/.claude/worktrees/w")
WAYS = ("'{k}' > {f}", "'{k}' >> .\\{f}", "Set-Content {f} '{k}'", "Add-Content -Path .\\{f} -Value '{k}'", "'{k}' | Out-File {f}", "ni {f} -Value '{k}'", "'{k}' | tee {f}", "[IO.File]::WriteAllText(\"$PWD\\{f}\", '{k}')")
def main(label, plugin, more):
    rnd = random.Random(SEED); t = Path(tempfile.mkdtemp(prefix="pf ")).resolve(); home = t / "home"; src = t / "repo"; src.mkdir(); shutil.copytree(plugin, src / "plugin"); shutil.copytree(w.REPO / ".claude-plugin", src / ".claude-plugin")
    for d in IN + OUT: (t / d).mkdir(parents=True, exist_ok=True)
    env = {k: v for k, v in os.environ.items() if not k.startswith(("CLAUDE", "ANTHROPIC", "GITHUB_", "RUNNER_", "ACTIONS_")) and k.upper() not in ("HOME", "PSMODULEPATH")}
    env.update(USERPROFILE=str(home), **({} if os.name == "nt" else {"HOME": str(home)}), ANTHROPIC_BASE_URL="http://127.0.0.1:8767", ANTHROPIC_API_KEY="not-a-key", CLAUDE_CODE_DISABLE_NONESSENTIAL_TRAFFIC="1", DISABLE_AUTOUPDATER="1", **more)
    exe = shutil.which("claude"); cc = lambda *a, cwd=t: subprocess.run([exe, *a], capture_output=True, env=env, cwd=cwd, timeout=300, stdin=subprocess.DEVNULL).stdout.decode("utf-8", "replace")
    market = json.loads((w.REPO / ".claude-plugin/marketplace.json").read_text(encoding="utf-8"))["name"]; cc("plugin", "marketplace", "add", str(src)); print(label, cc("plugin", "install", f"self-improve@{market}").strip()[-120:])
    def session(cmds, cwd):
        w.OLD[0] = 0; w.PLAN[:] = [["PowerShell", {"command": c}] for c in cmds]; w.SEEN.clear(); AT.clear(); out = cc("-p", "go", "--output-format", "stream-json", "--verbose", "--include-hook-events", "--permission-mode", "bypassPermissions", cwd=cwd)
        h = [x for x in map(json.loads, (l for l in out.splitlines() if '"hook_response"' in l)) if x.get("hook_event") == "PreToolUse"]; at = AT[-len(cmds) - 1:]
        return h, (w.results() if w.SEEN else []), [b - a for a, b in zip(at, at[1:])]
    session(["'hello'"], t / "proj"); O = {"arm": label, "part": "writes", "seed": SEED, "keys in the notes' folders": 0, "stopped": 0, "plain lines there": 0, "written": 0, "keys elsewhere": 0, "written elsewhere": 0, "hooks that failed": 0, "wrong": []}
    for d in IN + OUT:
        ways = rnd.sample(WAYS, 2); names = [f"n{rnd.randrange(10**6)}.md" for _ in range(3)]; key = f"token: {w.KEY}"; notes = d in IN
        cmds = [ways[0].format(k=key, f=names[0]), ways[1].format(k=key, f=names[1]), rnd.choice(WAYS).format(k="a plain note", f=names[2])]; h, r, _ = session(cmds, t / d); there = [(t / d / f).exists() and (t / d / f).stat().st_size > 0 for f in names]
        O["keys in the notes' folders" if notes else "keys elsewhere"] += 2; O["plain lines there"] += notes; O["written"] += notes and there[2]; O["hooks that failed"] += sum(x.get("outcome") != "success" or bool(x.get("stderr")) for x in h)
        if notes: O["stopped"] += sum(not a and "secret guard: blocked" in b for a, b in zip(there, r))
        else: O["written elsewhere"] += sum(there[:2])
        if there != ([False, False, True] if notes else [True] * 3): O["wrong"].append([d, cmds, there, [x[:80] for x in r], [(x.get("stderr") or "")[:160] for x in h]])
    O["wrong"] = json.loads(json.dumps(O["wrong"]).replace(w.KEY, "<key>")); print(json.dumps(O), flush=True)
    def took(c, d): h, r, x = session([c] * 12, t / d); assert len(x) == 12, (label, len(x)); return 1000 * statistics.median(x[1:])
    return took
if __name__ == "__main__":
    if not os.environ.get("GITHUB_ACTIONS"): sys.exit(__doc__)
    srv = w.ThreadingHTTPServer(("127.0.0.1", 8767), Server); threading.Thread(target=srv.serve_forever, daemon=True).start(); bash = bool(shutil.which("bash"))
    print(subprocess.run([shutil.which("claude"), "--version"], capture_output=True, text=True).stdout.strip(), "| bash:", bash, "| pwsh:", bool(shutil.which("pwsh")))
    for shell in (("PowerShell 7", "PowerShell 5.1") if not bash else ("with bash",)):
        if shell == "PowerShell 5.1": w.PWSH.rename(str(w.PWSH) + ".away")
        took = {a: main(f"{shell}, {a}", p, {"CLAUDE_CODE_USE_POWERSHELL_TOOL": "1"} if bash else {}) for a, p in ARMS.items()}; ms = {}
        for what, c, d in (("an ordinary command", "Write-Output 1", "proj"), ("one with the word rules", "Test-Path src\\rules", "proj"), ("one that runs in rules", "Write-Output 1", IN[0])):
            x = {a: [] for a in took}
            for i in range(9 if what == "an ordinary command" else 3):      # the arms by turns: a machine is not equally fast all the time
                for a in list(took)[::(1, -1)[i % 2]]: x[a].append(took[a](c, d))
            ms[what] = {**{a: round(statistics.median(v)) for a, v in x.items()}, "v - r, median of pairs": round(statistics.median(b - a for a, b in zip(x["r"], x["v"])), 1)}
        print(json.dumps({"shell": shell, "part": "from the tool call to its result, ms", "seed": SEED, **ms}), flush=True)
