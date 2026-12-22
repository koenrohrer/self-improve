# throwaway: which made-up text differs between the two forms, and is it every time. Prints numbers only.
import json, os, sys, tempfile, collections, time
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor
os.environ["PLUGIN"] = str(Path("plugin").resolve()); sys.path.insert(0, "dev"); import test_windows as tw, test_copilot_windows as t
sh, jobs, times = sys.argv[1], int(sys.argv[2]), int(sys.argv[3]); V = Path("plugin").resolve(); home = Path(tempfile.mkdtemp(prefix="ms ")).resolve() / f"h {sh} \u00eb"; proj = home / "my pr\u00f6j"; (home / ".claude/self-improve").mkdir(parents=True); proj.mkdir()
(home / ".claude/self-improve/settings.md").write_bytes(b"mode: auto\ncap: 999\n"); env = t.env_for(home, V); rule = str(home / ".claude/rules/x.md"); T = tw.texts(91, 60)
def one(x):
    i, n = x; s = T[i]; t0 = time.time(); w = tw.guard(sh, {"tool_name": "Write", "tool_input": {"file_path": rule, "content": s}}, tw.env_for(home, V)); was = w[0]; t1 = time.time()
    a = [("create", {"path": rule, "file_text": s}), ("edit", {"path": rule, "old_str": "a", "new_str": s}), ("apply_patch", {"input": "*** Begin Patch\n*** Update File: " + rule + "\n@@\n" + "\n".join("+" + y for y in s.split("\n")) + "\n*** End Patch\n"})][i % 3]
    r = t.hook(sh, t.GUARD, t.call(*a, proj), env); return i, was, t.denied(r), round(t1 - t0, 1), round(time.time() - t1, 1), 'LATE port' if 'checked in time' in repr(w) else '', 'LATE copilot' if 'checked in time' in repr(r) else ''
c = collections.defaultdict(list)
with ThreadPoolExecutor(jobs) as p:
    for i, *r in p.map(one, [(i, n) for n in range(times) for i in range(60)]): c[i].append(r)
print("REFUSED", sh, jobs, [i for i in c if any(r[0] == 2 for r in c[i])])
for i in c:
    if len({(r[0], r[1]) for r in c[i]}) > 1 or any(r[0] != r[1] for r in c[i]): print("DIFFERS", sh, jobs, i, "form", i % 3, json.dumps(c[i]))
print("LONGEST", sh, jobs, max(r[2] for v in c.values() for r in v), max(r[3] for v in c.values() for r in v))
