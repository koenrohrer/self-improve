"""Experiment 187: the six-writers case of test_si.py N times on one plugin, with every answer kept.
Run: python3 E187-probe.py PLUGIN_DIR N"""
import collections, os, re, subprocess, sys, tempfile, time
from pathlib import Path
plugin, n = Path(sys.argv[1]).resolve(), int(sys.argv[2]); si = plugin / "hooks/si.sh"; tot = collections.Counter(); longest = 0; lossy = 0; secs = []
for t in range(n):
    root = Path(tempfile.mkdtemp()).resolve(); home, proj = root / "home", root / "proj"; proj.mkdir(); (home / ".claude/self-improve").mkdir(parents=True)
    (home / ".claude/self-improve/settings.md").write_text("cap: 500\n")
    env = {"HOME": str(home), "SELF_IMPROVE_TODAY": "2026-12-08", "CLAUDE_PLUGIN_ROOT": str(plugin), "PATH": os.environ["PATH"]}
    t0 = time.time()
    ps = [subprocess.Popen(["/bin/bash", "-c", f'for i in 1 2 3 4 5 6 7 8 9 10; do echo "@{w}-$i"; echo "writer {w} fact $i holds for the gateway" | bash "{si}" note gateway 2>&1; done'], env=env, cwd=proj, stdout=subprocess.PIPE, text=True) for w in range(6)]
    outs = [p.communicate()[0] for p in ps]; longest = max(longest, time.time() - t0); secs.append(time.time() - t0); before = tot.copy()
    body = "".join(f.read_text() for f in (home / ".claude/rules/gateway.md", home / ".claude/self-improve/notes/gateway.md") if f.exists())
    for w, o in enumerate(outs):
        for part in o.split("@")[1:]:
            tag, _, ans = part.partition("\n"); i = tag.split("-")[1]; there = f"writer {w} fact {i} holds" in body; said = "Not saved" not in ans and "Saved" in ans
            tot[("there" if there else "MISSING") + ", " + ("answer says saved" if said else "answer says not saved" if "Not saved" in ans else "other answer")] += 1
            if not there or not said: print("trial", t, "writer", w, "fact", i, "->", ans.strip()[:200])
    lossy += any(k.startswith('MISSING') and tot[k] > before[k] for k in tot)
secs.sort(); print('RESULT', plugin.parent.name, f'trials with a lost note {lossy} of {n}, median {secs[n // 2]:.2f} s,', dict(tot), f"longest trial {longest:.1f} s")
