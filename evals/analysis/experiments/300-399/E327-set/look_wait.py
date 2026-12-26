#!/usr/bin/env python3
"""Row 86: where the five minutes go in a trial that is given up on Windows. Usage: look_wait.py MINUTES WORKERS PLUGIN..., by turns,
or --judge TRIES WORKERS OLD NEW for experiment 327: TRIES with each; it ends with 1 when a trial of NEW took over 30 seconds or did not answer as it should, or NEW is over a second slower at the median.
Each trial writes down its steps with the time (bash -x). For one that takes over 30 seconds it prints the step it stood at, what ran on the machine meanwhile, and what followed."""
import collections, os, re, subprocess, sys, tempfile, threading, time
from pathlib import Path
ROOT = Path(__file__).resolve().parents[3]; src = (ROOT / "dev/test_try.py").read_text(encoding="utf-8"); os.environ["CHECK_TEST"] = "1"; JUDGE = sys.argv[1] == "--judge"; ARGS = sys.argv[1 + JUDGE:]; ARMS = ARGS[2:]; TRIES = int(ARGS[0]) if JUDGE else 0; turn = iter(range(TRIES * len(ARMS) or 10**9)); times = collections.defaultdict(list); now = threading.local()
def part(a, b): return src[src.index(a):src.index(b, src.index(a))]
ns = {"__file__": str(ROOT / "dev/test_try.py")}; exec(src[:src.index("# -- a good skill")] + part("def large(", "b = large(*GOOD); ok("), ns)
real = subprocess.run; NT = os.name == "nt"; lock = threading.Lock(); seen = collections.Counter(); end = time.time() + (10**6 if JUDGE else 60 * float(ARGS[0]))
LIST = r'''Get-CimInstance Win32_Process | Where-Object { $_.Name -match 'bash|sh.exe|git|tar|find|sort|awk|xargs|stat|tr.exe|rm|powershell|sleep|du' } | ForEach-Object { "{0} up {1} began {2:HH:mm:ss.fff} threads {3} {4}" -f $_.ProcessId, $_.ParentProcessId, $_.CreationDate, $_.ThreadCount, ([string]$_.CommandLine).Substring(0, [Math]::Min(150, ([string]$_.CommandLine).Length)) }'''
def snapshot():
    a = real(["powershell.exe", "-NoProfile", "-Command", LIST], capture_output=True, text=True, errors="replace").stdout if NT else real(["ps", "-ef"], capture_output=True, text=True).stdout[-3000:]
    b = real([ns["BASH"], "-c", 'ps -l; for d in /proc/[0-9]*; do read -r w < $d/winpid; read -r u < $d/ppid; read -r g < $d/pgid; read -r n < $d/stat; echo "${d#/proc/} win $w up $u group $g: $n"; done 2>/dev/null'], capture_output=True, text=True, errors="replace").stdout if NT else ""
    return a + "\n-- Git Bash's own numbers\n" + b
def run(a, *k, **kw):
    if "try-skill" not in a: return real(a, *k, **kw)
    kw.pop("capture_output"); kw["env"] = {**kw["env"], "PS4": "+ $EPOCHREALTIME $BASHPID $LINENO ${FUNCNAME:-} "}; began = time.time(); shot = ""
    with tempfile.TemporaryFile() as out, tempfile.TemporaryFile() as err:
        p = subprocess.Popen([a[0], "-x", *a[1:]], stdout=out, stderr=err, **kw)
        try: p.wait(40)
        except subprocess.TimeoutExpired: shot = f"-- what ran after 40 seconds (this bash is {p.pid})\n" + snapshot(); p.wait()
        took = time.time() - began; out.seek(0); err.seek(0); o, e = out.read(), err.read()
    times[now.plugin].append(took); seen[now.plugin, "slow" if took > 30 else "as usual"] += 1
    if took > 30:
        L = e.decode("utf-8", "replace").split("\n"); T = [(float(m[1].replace(",", ".")), i) for i, l in enumerate(L) if (m := re.match(r"\++ (\d+[.,]\d+) ", l))]
        gap, i = max((b[0] - a_[0], b[1]) for a_, b in zip(T, T[1:]))
        with lock: print(f"\n==== {now.plugin}: a trial of {took:.0f} s, began {time.strftime('%H:%M:%S', time.localtime(began))}; it stood still for {gap:.0f} s before line {i}\n" + "\n".join(x[:260] for x in L[max(0, i - 14):i + 4]) + "\n" + shot, flush=True)
    return subprocess.CompletedProcess(a, p.returncode, o, e)
ns["subprocess"] = type("S", (), {**{k: getattr(subprocess, k) for k in ("DEVNULL", "PIPE", "CompletedProcess")}, "run": staticmethod(run)})
class Of(ns["Box"]):      # the same box, with the plugin that is asked for
    def run(self, *a, env={}, **k): p = Path(now.plugin).resolve(); return super().run(*a, si=p / "hooks/si.sh", env={**env, "CLAUDE_PLUGIN_ROOT": p.as_posix()}, **k)
ns["Box"] = Of
def work():
    while time.time() < end:
        with lock: i = next(turn, None)
        if i is None: return
        now.plugin = ARMS[i % len(ARMS)]
        try: b = ns["large"](*ns["GOOD"], slow=True); seen[now.plugin, ("given up" if "its copy took over" in b.out else "another answer") + (", FOLDER LEFT" if b.left() else "")] += 1
        except Exception as x: seen[f"the test itself failed: {x!r}"[:200]] += 1
ts = [threading.Thread(target=work) for _ in range(int(ARGS[1]))]; [t.start() for t in ts]; [t.join() for t in ts]
for k in sorted(seen): print(seen[k], *k)
middle = {k: sorted(x)[len(x) // 2] for k, x in times.items()}
for k, x in times.items(): print(k, f"seconds: middle {middle[k]:.2f}, highest {max(x):.1f}")
if JUDGE:
    old, new = ARMS; right = lambda k: sum(n for x, n in seen.items() if x[0] == k and x[1].startswith("given up"))
    good = right(new) == right(old) == TRIES and not seen[new, "slow"] and middle[new] <= middle[old] + 1
    print(f"on this machine: over 30 seconds {seen[old, 'slow']} of {TRIES} before, {seen[new, 'slow']} of {TRIES} now; as it should be: {good}"); sys.exit(not good)
