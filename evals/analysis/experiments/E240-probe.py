"""Experiment 240: the notes in VS Code Copilot on Windows. python probe.py <plugin of r> <plugin of v>, from the top of a checkout with v's tests in it.
Windows, with every bash and Claude Code taken away, VS Code unpacked in VSCODE (C:\\vscode) and `npm install ws` done. SEED picks the made-up texts, N how many.
Run it as `python -I -X utf8`. One JSON line for each part: counts and times only, never a text. All keys are fake."""
import json, os, random, re, shutil, subprocess, sys, tempfile
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
SEED, N = int(os.environ.get("SEED", "1")), int(os.environ.get("N", "60")); tmp = Path(tempfile.mkdtemp(prefix="pr ")).resolve(); arms = {}
for arm, src in zip("rv", sys.argv[1:3]):
    arms[arm] = tmp / arm; shutil.copytree(src, arms[arm])
    for f in [arms[arm], *arms[arm].rglob("*")]: os.utime(f, (1790000000, 1790000000))      # the same dates in both arms
os.environ["PLUGIN"] = str(arms["v"]); sys.path.insert(0, str(Path("dev").resolve()))
def say(part, **k): print(json.dumps({"part": part, "seed": SEED, **k}), flush=True)
if os.name != "nt": say("not Windows, nothing to measure"); shutil.rmtree(tmp); sys.exit()
import test_windows as tw, test_copilot_windows as t
def app(arm, name):
    q = subprocess.run(["node", "dev/test_copilot_app.cjs", os.environ.get("VSCODE", r"C:\vscode"), str(arms[arm]), "count"], capture_output=True, text=True, encoding="utf-8"); l = [x for x in q.stdout.splitlines() if x.startswith("{")]
    say("app", arm=arm, shell=name, **({k: v for k, v in json.loads(l[-1]).items() if k != "part"} if l else {"broken": True}))
seen = []; tw.ok = t.ok = lambda name, good, detail="": seen.append((name, bool(good)))
def hooks(sh):
    t.hooks(sh); P = f"PowerShell {sh}: "; mine = [(n[len(P):], g) for n, g in seen if n.startswith(P)]
    say("hooks", arm="v", shell=sh, passed=sum(g for _, g in mine), of=len(mine), failed=[n for n, g in mine if not g][:12], **tw.COUNT.get(P + "guard, cases of test_secret_guard", {}), ms=tw.COUNT.get(P + "ms"))
def made_up(sh):      # texts nobody looked at before: the guard in Copilot's form beside the port's in Claude Code's form; and facts with odd signs, saved and read back
    home = tmp / f"h {sh} \u00eb"; proj = home / "my pr\u00f6j"; (home / ".claude/self-improve").mkdir(parents=True); proj.mkdir(); (home / ".claude/self-improve/settings.md").write_bytes(b"mode: auto\ncap: 999\n")
    env = t.env_for(home, arms["v"]); r = random.Random(SEED); rule = str(home / ".claude/rules/x.md"); n = {"texts": 0, "refused in Claude Code's form": 0, "missed": 0, "false alarms": 0, "broken": 0}
    def one(x):
        i, s = x; was = t.calm(tw.guard, sh, {"tool_name": "Write", "tool_input": {"file_path": rule, "content": s}}, tw.env_for(home, arms["v"]))[0]
        a = [("create", {"path": rule, "file_text": s}), ("edit", {"path": rule, "old_str": "a", "new_str": s}), ("apply_patch", {"input": "*** Begin Patch\n*** Update File: " + rule + "\n@@\n" + "\n".join("+" + y for y in s.split("\n")) + "\n*** End Patch\n"})][i % 3]
        return i, was, t.denied(t.calm(t.hook, sh, t.GUARD, t.call(*a, proj), env))
    with ThreadPoolExecutor(4) as pool:
        for i, was, got in pool.map(one, enumerate(tw.texts(SEED, N))):
            n["texts"] += 1; n["refused in Claude Code's form"] += was == 2; n["missed"] += was == 2 and got != 2; n["false alarms"] += was == 0 and got == 2; n["broken"] += got not in (0, 2)
            if was != got: n.setdefault("which", []).append(i)
    say("made-up texts", arm="v", shell=sh, **n, late=len(t.late)); t.late.clear()
    c = t.context(t.begin(sh, env, proj)[1]); form = re.search(r"^@'\n<the fact>\n'@ \| & .*$", c, re.M)[0]; facts = ["note %d %s" % (i, " ".join(r.choice(tw.WORDS) for _ in range(r.randint(3, 12)))) for i in range(12)]
    saved = tw.tool(sh, form.replace("<the fact>", "\n".join(facts)).replace("<topic or repo>", "odd-signs"), env, proj)[1]; c = t.context(t.begin(sh, env, proj)[1])
    say("facts", arm="v", shell=sh, saved=sum(f"Saved: {f} -> " in saved for f in facts), read_back=sum(c.count(f"- [odd-signs] {f} (") == 1 for f in facts), of=len(facts))
for part in os.environ.get("PARTS", "app hooks made-up").split():
    if part == "app": [app(a, "7" if shutil.which("pwsh") else "5.1") for a in "rv"]      # one after the other: two VS Codes at once would take each other's time
    else:
        for sh in os.environ.get("SHELLS", "5.1 7").split(): {"hooks": hooks, "made-up": made_up}[part](sh)
shutil.rmtree(tmp, ignore_errors=True)
