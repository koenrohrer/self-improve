#!/usr/bin/env python3
"""Two copies of the plugin, taken in turns on the same prompts and notes: the time of the prompt hook, and whether it prints the same.
Two times: on the clock, and of the processor (user and system, of the hook and what it starts), which other programs on the machine disturb far less.
Then the 200 messages of evals/analysis/data/heldout.json, written by somebody who knew neither the plugin nor its tests: each must print the same in both.
Run: python3 dev/drafts/track-probe.py OLD_PLUGIN NEW_PLUGIN [ROUNDS] [WORD]. WORD: only the prompts with it in their name. The notes: 8 loaded topics with 5 notes each, 12 that wait, one repo with 6 notes."""
import json, os, statistics as st, subprocess, sys, tempfile, time
try: import resource; cpu = lambda: sum(resource.getrusage(resource.RUSAGE_CHILDREN)[:2]) * 1000
except ImportError: cpu = lambda: 0.0        # Windows
from pathlib import Path
old, new, rounds = Path(sys.argv[1]).resolve(), Path(sys.argv[2]).resolve(), int(sys.argv[3]) if len(sys.argv) > 3 else 40
NT = os.name == "nt"; BASH = os.environ.get("TEST_BASH", r"C:\Program Files\Git\bin\bash.exe" if NT else "/bin/bash")
W = "gateway invoice ledger cluster schema retry webhook tenant region budget vendor payroll sandbox metric replica bucket quota digest scanner router".split()
def world(plugin):
    root = Path(tempfile.mkdtemp(prefix="spd-")).resolve(); proj = root / "proj"; proj.mkdir(); c = root / "home/.claude"
    def topic(i): return "<!-- managed by self-improve -->\n# T\n" + "".join(f"- The {W[(i + j) % 20]} {W[(i * 3 + j) % 20]} of topic{i} goes to queue number {j} (2026-11, told by user)\n" for j in range(5))
    for i in range(20): p = c / ("rules" if i < 8 else "self-improve/notes") / f"topic{i}.md"; p.parent.mkdir(parents=True, exist_ok=True); p.write_bytes(topic(i).encode())
    (c / "self-improve/settings.md").write_bytes(b"mode: auto\nloaded_notes: 8000\n"); (proj / "CLAUDE.local.md").write_bytes("".join(f"- Tests of part {j} need the {W[j]} fixture (2026-11, told by user)\n" for j in range(6)).encode())
    env = {"HOME": str(root / "home"), "USERPROFILE": str(root / "home"), "SELF_IMPROVE_TODAY": "2026-12-08", "CLAUDE_PLUGIN_ROOT": plugin.as_posix(), "CLAUDE_CODE_DISABLE_AUTO_MEMORY": "1", "PATH": os.environ["PATH"], **{x: os.environ[x] for x in ("TEMP", "TMP", "SYSTEMROOT") if x in os.environ}}
    def run(mode, **f):
        data = json.dumps({"session_id": "s1", "cwd": proj.as_posix(), **f}).encode(); c0 = cpu(); t = time.perf_counter()
        q = subprocess.run([BASH, (plugin / "hooks/si.sh").as_posix(), mode], input=data, capture_output=True, env=env, cwd=proj); ms = (time.perf_counter() - t) * 1000; run.cpu = cpu() - c0
        return ms, (q.stdout + q.stderr).decode("utf-8", "replace").replace(plugin.as_posix(), "@").replace(str(root), "@")
    return run
PROMPTS = {"ordinary": "add a verbose flag to the export command and a test for it", "names a loaded topic": "why does topic3 drop the last row of the report", "names a waiting topic": "look at topic12 before you change the job",
           "two telling words": "the ledger and the cluster disagree about the totals, find out why", "a fact": "fyi the invoices are closed on the third working day", "2 KB paste": "what went wrong here? " + "2026-12-09 12:00:01 ERROR module x failed with status 7 " * 36}
runs = {"old": world(old), "new": world(new)}; same = runs["old"]("session-start", source="startup")[1] == runs["new"]("session-start", source="startup")[1]
print("session start prints the same:", same)
worst = 0
for name, text in PROMPTS.items():
    if len(sys.argv) > 4 and sys.argv[4] not in name: continue
    t = {"old": [], "new": []}; c = {"old": [], "new": []}; diff = 0
    for i in range(rounds):
        got = {}
        for arm in (("old", "new") if i % 2 else ("new", "old")): ms, got[arm] = runs[arm]("prompt", prompt=text); t[arm].append(ms); c[arm].append(runs[arm].cpu)
        diff += got["old"] != got["new"]
    a, b = st.median(t["old"]), st.median(t["new"]); worst = max(worst, b - a); same &= not diff
    print(f"{name:22} old {a:6.1f} ms, new {b:6.1f} ms, {b - a:+5.1f}, in pairs {st.median(y - x for x, y in zip(t['old'], t['new'])):+5.1f}; processor {st.median(c['old']):6.1f}, {st.median(c['new']):6.1f}, {st.median(c['new']) - st.median(c['old']):+5.1f}; other text in {diff} of {rounds}", flush=True)
if len(sys.argv) < 5:
    said = [m["text"] for m in json.loads((Path(__file__).resolve().parents[2] / "evals/analysis/data/heldout.json").read_text(encoding="utf-8"))]; other = sum(runs["old"]("prompt", prompt=x)[1] != runs["new"]("prompt", prompt=x)[1] for x in said)
    same &= not other; print(f"independent messages with another text: {other} of {len(said)}")
print("largest difference of medians", round(worst, 1), "ms; same text everywhere:", same)
