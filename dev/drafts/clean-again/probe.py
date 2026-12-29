#!/usr/bin/env python3
"""Experiment 377: probe.py <plugin b> <plugin v>, with SEED. A copy of the project made for the trial of a skill is deleted again for about a second when it cannot be deleted at once, and named when it stays.
b is the plugin without the change, v has it. No model; made-up homes and projects, through the helpers of dev/test_try.py. It judges its conditions itself and ends with 1 when one does not hold.

1 Windows, v: trials that are stopped while they copy, the machine idle and busy, for MINUTES: no folder is left. How many b leaves is only told
2 the folder cannot be deleted for a moment (0.3 to 0.7 s): v leaves nothing and says nothing of it, b leaves it. On Windows a program holds a file in it, elsewhere an rm fails 3 to 7 times
3 it cannot be deleted at all: the reply of v begins as that of b does, its last line names the folder, the skill is kept, and it takes at most 4 seconds longer. A day later the next trial takes the folder away
4 trials that go well, that find a broken step, that wait for a step by hand and are begun again: v and b say and keep the same, and leave nothing
5 how long a trial takes"""
import collections, os, random, re, shutil, statistics, subprocess, sys, tempfile, threading, time
from pathlib import Path
REPO = Path(__file__).resolve().parents[3]; NT = os.name == "nt"; SEED = int(os.environ.get("SEED", "1")); MINUTES = float(os.environ.get("MINUTES", "10")); PAIRS = int(os.environ.get("PAIRS", "20")); R = random.Random(SEED); wrong = []
def hold(what, good, told=""): print(("ok   " if good else "FAIL ") + f"{what} | {str(told)[:2000]}", flush=True); good or wrong.append(what)
os.environ["CHECK_TEST"] = "x"; src = (REPO / "dev/test_try.py").read_text(encoding="utf-8"); k = src.index("# -- a bwrap that does not start"); i = src.index("def large("); j = src.index("\nb = large(", i); line = next(l for l in src.split("\n") if l.startswith("SI = "))
A = {}; path = os.environ["PATH"]
for arm, plug in zip("bv", sys.argv[1:3]):
    os.environ["PATH"] = path; A[arm] = {"__file__": str(REPO / "dev/test_try.py"), "__name__": "x"}
    exec(compile((src[:k] + "\n" + src[i:j]).replace(line, line.split(";", 1)[0].split("=")[0] + f"= Path({str(Path(plug).resolve() / 'hooks/si.sh')!r});" + line.split(";", 1)[1]), arm, "exec"), A[arm])
SAID = "could not be deleted. It is in "
class Held:      # for a run of BOX: its si-try folder cannot be deleted, for SECS after the deleting began, or until the run is over
    def __init__(self, box, secs): self.box, self.secs, self.env, self.done, self.held = box, secs, {}, False, False
    def __enter__(self):
        if NT: self.t = threading.Thread(target=self.watch); self.t.start()
        else:
            self.d = Path(tempfile.mkdtemp()); (self.d / "n").write_text(str(round(self.secs * 10) if self.secs else 9999)); (self.d / "rm").write_text(f'#!/bin/sh\ncase "$*" in "-r "*/si-try.??????) n=$(cat "{self.d}/n"); if [ "$n" -gt 0 ]; then echo $((n - 1)) > "{self.d}/n"; exit 1; fi ;; esac\nexec /bin/rm "$@"\n'); (self.d / "rm").chmod(0o755); self.env = {"PATH": f"{self.d}:{os.environ['PATH']}"}; self.held = True
        return self
    def watch(self):
        while not self.done:
            for d in self.box.tmp.glob("si-try.??????"):
                if not (d / "tmp").is_dir(): continue
                try: f = open(d / "tmp/held", "wb")      # Python lets others read and write it, but not delete it
                except OSError: continue
                self.held = True
                while (d / "home").exists() and (d / "copy").exists() and not self.done: time.sleep(.005)
                t = time.time()
                while not self.done and (not self.secs or time.time() - t < self.secs): time.sleep(.005)
                f.close(); return
            time.sleep(.002)
    def __exit__(self, *_):
        self.done = True
        if NT: self.t.join()
        else: shutil.rmtree(self.d)
def go(arm, steps=None, secs=None, never=False, also=()):
    g = A[arm]; b = g["Box"]().ran(*g["RUN"]).draft(steps or g["GOOD"]); t = time.time()
    if secs or never:
        with Held(b, None if never else secs) as h: o = b.run(*g["W"], *also, env=h.env)
        assert h.held, "the folder was never held"
    else: o = b.run(*g["W"], *also)
    b.secs = time.time() - t; b.o = o; return b
plain = lambda s: re.sub(r"\S*si-try\.\w{6}", "<copy>", s)

if NT:
    C = collections.Counter(); end = time.time() + 60 * MINUTES; half = time.time() + 30 * MINUTES; bad = []
    for load in (0, (os.cpu_count() or 4) * 2):
        L = [subprocess.Popen([sys.executable, "-c", "while True: pass"]) for _ in range(load)]
        while time.time() < (end if load else half):
            arm = R.choice("bvvv"); g = A[arm]; b = g["large"](*g["GOOD"], slow=True); C[arm, "busy" if load else "idle"] += 1; C[arm, "left"] += bool(b.left())
            if "its copy took over 0 seconds" not in b.out or not b.out.startswith("Saved:") or arm == "v" and (b.left() or SAID in b.out): bad.append((arm, b.out[-300:], b.err[-200:], b.left()))
        [(p.kill(), p.wait()) for p in L]
    n = C["v", "idle"] + C["v", "busy"]; hold("1 v: nothing is left of a copy that was stopped", not bad and n >= 25 * MINUTES / 2 and C["v", "busy"] >= 3, f"{len(bad)} wrong, {dict(C)} {bad[:3]}")
bad = []
for _ in range(8):
    s = R.uniform(.3, .7); b, v = go("b", secs=s), go("v", secs=s)
    if v.left() or SAID in v.o or not v.o.startswith("Saved:") or plain(v.o) != plain(b.o) or len(b.left()) != 1: bad.append((round(s, 2), v.o[-300:], v.err[-200:], v.left(), b.left()))
hold("2 held for a moment: gone with v, left with b", not bad, f"{len(bad)} wrong of 8 {bad[:2]}")
bad = []; more = []
for _ in range(4):
    b, v = go("b", never=True), go("v", never=True); more.append(round(v.secs - b.secs, 2)); l = v.o.rstrip("\n").split("\n"); x = v.left(); good = plain(v.o).startswith(plain(b.o)) and SAID in l[-1] and len(x) == 1 and x[0] in l[-1] and v.o.count(SAID) == 1 and v.kept() == b.kept() != ""
    if good: os.utime(v.tmp / x[0], (1e9, 1e9)); v.draft(A["v"]["GOOD"], name="second"); o = v.run(*A["v"]["W"], name="second"); good = not v.left() and SAID not in o
    if not good: bad.append((v.o[-500:], v.err[-200:], b.o[-300:], x, v.left()))
hold("3 never to be deleted: said last, all else as before, and gone a day later", not bad and max(more) <= 4, f"{len(bad)} wrong of 4, seconds longer {more} {bad[:2]}")
bad = []
hand = ["Set the version in `VERSION`.", A["b"]["GOOD"][4]]; ways = {"good": lambda a: [go(a)], "broken": lambda a: [go(a, ["Build: `bin/build`"])], "failing": lambda a: [go(a, [*A[a]["GOOD"][:1], "Check: `make check 2>&1 | tail -5; false`"])], "by hand": lambda a: [go(a, hand)], "begun again": lambda a: [again(a)], "large": lambda a: [whole(a)]}
def again(a): b = go(a, hand); b.o += b.run(*A[a]["W"]); return b
def whole(a): b = A[a]["large"](*A[a]["GOOD"]); b.o = b.out; return b
for w, f in ways.items():
    b, v = f("b")[0], f("v")[0]
    if plain(b.o) != plain(v.o) or b.kept() != v.kept() or len(b.left()) != len(v.left()) or len(v.left()) != (w in ("by hand", "begun again")) or SAID in v.o: bad.append((w, b.o[-300:], v.o[-300:], b.left(), v.left()))
hold("4 all else: b and v say, keep and leave the same", not bad, f"{len(bad)} wrong of {len(ways)} {bad[:2]}")
T = {"b": [], "v": []}
for n in range(PAIRS):
    for a in ("bv", "vb")[n % 2]: T[a].append(go(a).secs)
q = statistics.median(y / x for x, y in zip(T["b"], T["v"])); hold("5 how long a trial takes", q <= 1.10, f"{q:.3f}, b {statistics.median(T['b']):.2f} s, v {statistics.median(T['v']):.2f} s, {PAIRS} pairs")
print(f"{len(wrong)} conditions do not hold: {wrong}" if wrong else "all conditions hold"); sys.exit(bool(wrong))
