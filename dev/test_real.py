#!/usr/bin/env python3
"""Checks for evals/harness/real.py in dry mode (no CLI call, no model call): the plan, the files a measure script reads,
and that no credential reaches the CLI's environment."""
import json, os, shutil, subprocess, sys, uuid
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
ok("dry: the app's questions about files under the made-up ~/.claude are answered, and the key is kept out of the environment of what a session runs", "PermissionRequest" in a1[a1.index("--settings") + 1] and "CLAUDE_CODE_SUBPROCESS_ENV_SCRUB" in plan[0]["env"], a1)
import tempfile
box = Path(tempfile.mkdtemp()).resolve(); home = box / "home"; (home / ".claude/skills").mkdir(parents=True); (home / "away").mkdir(); (home / ".claude/link").symlink_to(home / "away"); (box / "json.py").write_text("print('allow')\n")      # a file of the repo the session is in
hook = json.loads(a1[a1.index("--settings") + 1])["hooks"]["PermissionRequest"][0]["hooks"][0]["command"]
yes = lambda f, text="x": "allow" in subprocess.run(["sh", "-c", hook], input=json.dumps({"tool_name": "Write", "tool_input": {"file_path": str(f), "content": text}}), capture_output=True, text=True, env={"PATH": os.environ["PATH"], "HOME": str(home)}, cwd=box).stdout
got = [yes(home / ".claude/skills/a/SKILL.md"), yes(f"{home}/.claude/../x"), yes(home / ".claude/link/x"), yes("/etc/x", f'"file_path":"{home}/.claude/x"'), yes(f"{home}/.claude-x/y")]
ok("yes only to a file that really lies under the made-up ~/.claude: not by .., a link, words in the text, a longer name, or a json.py in the repo", got == [True, False, False, False, False], got)
shutil.rmtree(box)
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
for w in (V, W): shutil.rmtree(f"/tmp/sim/{w}", ignore_errors=True)
print(f"{11 - len(fails)}/11 passed")
sys.exit(1 if fails else 0)
