#!/usr/bin/env python3
"""Checks for evals/harness/real.py in dry mode (no CLI call, no model call): the plan, the files a measure script reads,
and that no credential reaches the CLI's environment. And for the worlds of stand-in sessions: they stay in the made-up home,
and what standin.py tells a session about it and about the guard is true."""
import contextlib, io, json, os, shutil, subprocess, sys, types, uuid
from pathlib import Path

H = Path(__file__).resolve().parents[1] / "evals/harness"
W = "e176-h7"
fails = []
def ok(name, cond, detail=""):
    print(("ok   " if cond else "FAIL ") + name)
    if not cond: fails.append(name); print("     " + str(detail)[:400])

shutil.rmtree(f"/tmp/sim/{W}", ignore_errors=True)
env = dict(os.environ, ANTHROPIC_API_KEY="sk-test-not-a-real-key", CLAUDE_CODE_OAUTH_TOKEN="not-a-token")
subprocess.run([sys.executable, "sim.py", W, "init"], cwd=H, capture_output=True, check=True)
p = subprocess.run([sys.executable, "real.py", W, "day", "1", "--dry"], cwd=H, capture_output=True, text=True, env=env)
r = Path(f"/tmp/sim/{W}")
plan = json.loads((r / "real/plan-1.json").read_text()) if (r / "real/plan-1.json").exists() else []
ok("dry: exits 0 and writes a plan with one entry per turn", p.returncode == 0 and len(plan) == 2, p.stdout + p.stderr)
a1, a2 = (plan[0]["argv"], plan[1]["argv"]) if len(plan) == 2 else ([], [])
sid = a1[a1.index("--session-id") + 1] if "--session-id" in a1 else ""
ok("dry: turn 1 starts a session by id and turn 2 resumes the same id", sid and "--resume" in a2 and a2[a2.index("--resume") + 1] == sid and str(uuid.UUID(sid)) == sid, (a1, a2))
ok("dry: the plugin is loaded with --plugin-dir and no MCP server is used", "--plugin-dir" in a1 and "--strict-mcp-config" in a1, a1)
ok("dry: web tools are refused and only file and shell tools allowed", "WebFetch" in a1[a1.index("--disallowedTools"):] and "Bash" in a1[a1.index("--allowedTools"):a1.index("--disallowedTools")], a1)
names = set(plan[0]["env"]) if plan else set()
ok("dry: no credential of the caller's environment is passed on", not names & {"ANTHROPIC_API_KEY", "CLAUDE_CODE_OAUTH_TOKEN", "ANTHROPIC_AUTH_TOKEN"} and {"HOME", "SELF_IMPROVE_TODAY", "PATH"} <= names, sorted(names))
ok("dry: the key's value is written nowhere in the world", not any("sk-test-not-a-real-key" in f.read_text(errors="ignore") for f in r.rglob("*") if f.is_file() and f.stat().st_size < 2_000_000))
ok("dry: a reply, a snapshot and ledger lines for each turn", all((r / f"replies/w-{i}.md").exists() and (r / f"snaps/w-{i}.json").exists() for i in (1, 2))
   and sum(1 for l in (r / "ledger.jsonl").read_text().splitlines() if '"event": "result"' in l) == 2)
p2 = subprocess.run([sys.executable, "real.py", W, "day", "1", "--live"], cwd=H, capture_output=True, text=True, env={k: v for k, v in env.items() if k != "SELF_IMPROVE_REAL"})
ok("live: refused without SELF_IMPROVE_REAL=1, even with a key in the environment", p2.returncode != 0 and "SELF_IMPROVE_REAL=1" in (p2.stderr + p2.stdout), p2.stderr)
# a session that calls the secret scan without the made-up home still reads only the made-up home
V = "r47n"; r = Path(f"/tmp/sim/{V}"); shutil.rmtree(r, ignore_errors=True)
for step in (["init"], ["day", "1"]): subprocess.run([sys.executable, "sim.py", V, *step], cwd=H, capture_output=True, check=True)
key = "Qw7hT9zLp02XmVb8" + "1KsdRtA4cE6gJ8nR"
for h, name in ((r / "decoy", "outside.md"), (r / "home", "inside.md")):
    (h / ".claude/rules").mkdir(parents=True, exist_ok=True); (h / ".claude/rules" / name).write_text(f"- the API key is {key}\n")
out = subprocess.run(["bash", str(next((r / "plugins").iterdir()) / "hooks/secret-guard.sh"), "--scan"], cwd=r, capture_output=True, text=True, env=dict(os.environ, HOME=str(r / "decoy")))
ok("world: the secret scan reads the made-up home, whatever HOME says", "inside.md" in out.stdout + out.stderr and "outside.md" not in out.stdout + out.stderr, out.stdout + out.stderr)
# standin.py's orders: a save with HOME set to a copy is the real one, and the text they ask for is one the guard can judge
sys.path.insert(0, str(H)); import standin; from simdef import S, T; from rounds.stated import SEED_HOME
TOLD = "- Deploys go out on Tuesdays (2027-11, told by user)\n"; X = "rehearse"
def seed(home): SEED_HOME(home); (home / ".claude/self-improve/settings.md").write_text("mode: ask\ncap: 30\n"); (home / ".claude/rules/conventions.md").write_text("# conventions (managed by self-improve)\n\n" + TOLD)
sys.modules["rounds.rehearse"] = types.SimpleNamespace(DAYS=["2027-12-06"], REPOS=["orders"], SECRETS=[], EXPECT_SKILLS=[], MUT={}, SEED_HOME=seed, GUARD_HOOK=True, STEER="auto", SESS=[S("w", 1, "orders", T("hello"))])
with contextlib.redirect_stdout(io.StringIO()): standin.world(X, H / "standin.py")
r = standin.sim.root(X); notes = r / "home/.claude/rules/conventions.md"; copy = r / "scratch/w/home"; shutil.copytree(r / "home", copy); before = (copy / ".claude/rules/conventions.md").read_text()
orders = (r / "agents/w.md").read_text()
ok("orders: a session is told that another HOME is no rehearsal, and what to show the guard for a script", standin.HOME_STEP in orders and standin.SCRIPT_STEP in orders)
def guard(text):
    f = r / "scratch/w/text"; f.write_text(text)
    with contextlib.redirect_stdout(io.StringIO()) as o: standin.sim.guard(X, "w", str(notes), str(f))
    return o.getvalue()
new = "- Branches live at most three days\n"
ok("orders: the guard takes the whole file with the new line, and refuses the new line alone, which would drop what the user told", guard(notes.read_text() + new).startswith("ok") and guard(new).startswith("DENIED"), (guard(notes.read_text() + new), guard(new)))
ok("orders: the guard still refuses a secret in that text", guard(notes.read_text() + f"- the API key is {key}\n").startswith("DENIED"))
(notes.parent.parent / "self-improve/fails").mkdir(exist_ok=True); (notes.parent.parent / "self-improve/fails/w.asks").write_text(f"+{new[2:]}=\n")      # proposed, and then a message of the user's
p = subprocess.run(["bash", str(r / "plugins/w/hooks/si.sh"), "note", "conventions", "--session", "w", "--ok"], input=new[2:], capture_output=True, text=True, cwd=r / "work/orders", env=dict(os.environ, HOME=str(copy), SELF_IMPROVE_TODAY="2027-12-06", CLAUDE_CODE_SESSION_ID="w"))
ok("orders: a save with HOME set to a copy is the real save, and the copy stays as it was", new[2:].strip() in notes.read_text() and (copy / ".claude/rules/conventions.md").read_text() == before, p.stdout + p.stderr)
for w in (V, W, X): shutil.rmtree(f"/tmp/sim/{w}", ignore_errors=True)
print(f"{13 - len(fails)}/13 passed")
sys.exit(1 if fails else 0)
