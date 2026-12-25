#!/usr/bin/env python3
"""After experiment 322: how often a copy that is given up leaves its folder behind, by turns with several plugins. Usage: look_left.py MINUTES WORKERS PLUGIN...
Not a deciding run: it asks whether the check that failed on Windows fails without the change too, and what lies in the folder that is left."""
import collections, os, sys, threading, time
from pathlib import Path
ROOT = Path(__file__).resolve().parents[3]; src = (ROOT / "dev/test_try.py").read_text(encoding="utf-8"); os.environ["CHECK_TEST"] = "1"
def part(a, b): return src[src.index(a):src.index(b, src.index(a))]
ns = {"__file__": str(ROOT / "dev/test_try.py")}; exec(src[:src.index("# -- a good skill")] + part("def large(", "b = large(*GOOD); ok("), ns)
end = time.time() + 60 * float(sys.argv[1]); seen = collections.Counter(); took = collections.defaultdict(list); lock = threading.Lock()
class Of(ns["Box"]):      # the same box, with the plugin that is asked for
    def run(self, *a, env={}, **k): p = Path(now.plugin).resolve(); return super().run(*a, si=p / "hooks/si.sh", env={**env, "CLAUDE_PLUGIN_ROOT": p.as_posix()}, **k)
now = threading.local(); ns["Box"] = Of
def work(n):
    i = n
    while time.time() < end:
        now.plugin = sys.argv[3:][i % len(sys.argv[3:])]; i += 1; t = time.time()
        try: b = ns["large"](*ns["GOOD"], slow=True)
        except Exception as e: seen[now.plugin, "the test itself failed: " + type(e).__name__] += 1; continue
        left = b.left(); what = "given up, nothing left" if "its copy took over" in b.out and not left else "given up, FOLDER LEFT" if left else "not given up"
        with lock:
            seen[now.plugin, what] += 1; took[now.plugin].append(time.time() - t)
            if left: time.sleep(1); print(now.plugin, "left:", [str(f.relative_to(b.tmp)) for f in b.tmp.rglob("*")][:20], "| a second later it can be removed:", all(gone(b.tmp / x) for x in left), flush=True)
            elif what == "not given up": print(now.plugin, b.out[:300], b.err[:300], flush=True)
def gone(d):
    try: ns["shutil"].rmtree(d); return True
    except OSError as e: print("  ", e); return False
ts = [threading.Thread(target=work, args=(n,)) for n in range(int(sys.argv[2]))]; [t.start() for t in ts]; [t.join() for t in ts]
for k in sorted(seen): print(seen[k], *k)
for k, x in took.items(): print(k, "seconds: middle", round(sorted(x)[len(x) // 2], 1))
