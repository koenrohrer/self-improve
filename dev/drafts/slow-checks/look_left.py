#!/usr/bin/env python3
"""After experiment 322: how often a copy that is given up leaves its folder behind, by turns with several plugins. Usage: look_left.py MINUTES WORKERS PLUGIN...,
or --judge TRIES WORKERS OLD NEW for limit 5 of experiment 326: TRIES with each plugin; it ends with 1 when NEW leaves a folder, or a try of either does not end as it should.
Without --judge it is a look: it asks whether the check that failed on Windows fails without the change too, and what lies in the folder that is left."""
import collections, os, sys, threading, time
from pathlib import Path
ROOT = Path(__file__).resolve().parents[3]; src = (ROOT / "dev/test_try.py").read_text(encoding="utf-8"); os.environ["CHECK_TEST"] = "1"
def part(a, b): return src[src.index(a):src.index(b, src.index(a))]
ns = {"__file__": str(ROOT / "dev/test_try.py")}; exec(src[:src.index("# -- a good skill")] + part("def large(", "b = large(*GOOD); ok("), ns)
JUDGE = sys.argv[1] == "--judge"; ARGS = sys.argv[1 + JUDGE:]; ARMS = ARGS[2:]; TRIES = int(ARGS[0]) * len(ARMS) if JUDGE else 0; turn = iter(range(TRIES or 10**9))
end = time.time() + (10**6 if JUDGE else 60 * float(ARGS[0])); seen = collections.Counter(); took = collections.defaultdict(list); lock = threading.Lock()
class Of(ns["Box"]):      # the same box, with the plugin that is asked for
    def run(self, *a, env={}, **k):
        p = Path(now.plugin).resolve(); t = time.time(); o = super().run(*a, si=p / "hooks/si.sh", env={**env, "CLAUDE_PLUGIN_ROOT": p.as_posix()}, **k); now.took = time.time() - t; return o
now = threading.local(); ns["Box"] = Of
def work():
    while time.time() < end:
        with lock: i = next(turn, None)
        if i is None: return
        now.plugin = ARMS[i % len(ARMS)]; t = time.time()
        try: b = ns["large"](*ns["GOOD"], slow=True)
        except Exception as e: seen[now.plugin, "the test itself failed: " + type(e).__name__] += 1; continue
        left = b.left(); what = "given up, nothing left" if "its copy took over" in b.out and not left else "given up, FOLDER LEFT" if left else "not given up"
        with lock:
            seen[now.plugin, what] += 1; took[now.plugin].append(now.took)
            if time.time() - t > 30: print(now.plugin, f"slow: {time.time() - t:.0f} s, of them {now.took:.0f} in the trial itself", flush=True)
            if left: time.sleep(1); print(now.plugin, "left:", [str(f.relative_to(b.tmp)) for f in b.tmp.rglob("*")][:20], "| a second later it can be removed:", all(gone(b.tmp / x) for x in left), flush=True)
            elif what == "not given up": print(now.plugin, b.out[:300], b.err[:300], flush=True)
def gone(d):
    try: ns["shutil"].rmtree(d); return True
    except OSError as e: print("  ", e); return False
ts = [threading.Thread(target=work) for _ in range(int(ARGS[1]))]; [t.start() for t in ts]; [t.join() for t in ts]
for k in sorted(seen): print(seen[k], *k)
for k, x in took.items(): print(k, "seconds of a trial: middle", round(sorted(x)[len(x) // 2], 1), "highest", round(max(x), 1), "over 30:", sum(y > 30 for y in x))
if JUDGE:
    good = lambda k: seen[k, "given up, nothing left"]; left = lambda k: seen[k, "given up, FOLDER LEFT"]; old, new = ARMS
    print("limit 5 on this machine: the plugin before left", left(old), "of", good(old) + left(old), "; this one left", left(new), "of", good(new) + left(new)); sys.exit(not (good(new) == TRIES // 2 == good(old) + left(old)))
