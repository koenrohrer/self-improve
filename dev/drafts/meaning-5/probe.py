"""Is a note found when the request says it in other words, and are ordinary requests left alone? python3 -I probe.py <plugin of r> <plugin of t>, from the top of the repo, with SEED, and R and V, the two commits. Prints counts and times only.
r is 0.2.134 or a later state, t the same with this change. Both get the same 120 notes in homes of their own, with the same eight example requests by each of two writers.
SEED puts the topics in another order, which decides between topics that fit equally well. TRIAL=1 takes work/, the set the rule was chosen on, in place of the held-back set/."""
import json, os, shutil, statistics, subprocess, sys, tempfile, time
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor
sys.dont_write_bytecode = True; DEV = Path("dev").resolve(); HERE = Path(__file__).resolve().parent; sys.path[:0] = [str(DEV), str(DEV / "meaning")]
import test_meaning as t
SEED, TRIAL = int(os.environ.get("SEED", "1")), bool(os.environ.get("TRIAL")); FROM = "work" if TRIAL else "set"; WRITERS = ("opus", "sonnet")
TMP = Path(tempfile.mkdtemp(prefix="mng-")).resolve(); PLUG = {}
t.SET = TMP / "set"; shutil.copytree(HERE / FROM, t.SET)
for arm, src in zip("rt", sys.argv[1:3]):          # both versions with one date on every file
    PLUG[arm] = TMP / f"plugin-{arm}"; shutil.copytree(src, PLUG[arm])
    for p in [PLUG[arm], *PLUG[arm].rglob("*")]: os.utime(p, (1.7e9, 1.7e9))
def say(part, **k): print(json.dumps({"part": part, "seed": SEED, "trial": TRIAL, **k}), flush=True)
def home(arm, w=None): return t.filled(PLUG[arm], w and t.read(f"eight-{w}.json"), SEED)
notes, asks, by2 = t.read("notes.json"), t.read("requests.json"), t.read("requests-sonnet.json")
say("set", folder=FROM, topics=len(notes), notes=sum(map(len, notes.values())), requests=len(asks), **{"by the second writer": len(by2), "ordinary requests": len(t.read("ordinary.json")), "longer ordinary requests": len(t.read("ordinary-opus.json")), "that share a word": len(t.read("same-words.json")),
    "requests that share a word": sum(bool(t.shared(a["request"], a["topic"], notes[a["topic"]][a["note"]])) for a in asks + by2),
    **{f"letters a note, {w}": round(statistics.mean(len(x) for v in t.read(f"eight-{w}.json").values() for x in v)) for w in WRITERS},
    "notes without their eight": sum(len(x.split(" / ")) != 8 for w in WRITERS for v in t.read(f"eight-{w}.json").values() for x in v)})
parts = [PLUG["t"] / "hooks/si.sh", *(PLUG["t"] / "hooks/lib").glob("*.sh")]
say("version", r=os.environ["R"], v=os.environ["V"], **{"the checkout has v's plugin": subprocess.run(["git", "diff", "--quiet", os.environ["V"], "--", "plugin"]).returncode == 0, "lines of the longest part": max(len(p.read_text(encoding="utf-8").splitlines()) for p in parts)})
arms = [("r", "r"), ("t", "t")] + [(f"{a} {w}", a, w) for w in WRITERS for a in "rt"]
with ThreadPoolExecutor(4) as pool: homes = list(pool.map(lambda a: home(*a[1:]), arms))
with ThreadPoolExecutor(2) as pool: scores = list(pool.map(lambda x: (x[0], t.score(x[1])), zip([a[0] for a in arms], homes)))
for a, c in scores: say("counts " + a, **{k: v for k, v in c.items() if not k.startswith("of")})
# For the times, two by two: fresh homes, because what the hook has seen before costs time too
pairs = [("r", None), ("t", None), ("r", "opus"), ("t", "opus"), ("r", "sonnet"), ("t", "sonnet"), ("r", "opus"), ("t", "opus")]
with ThreadPoolExecutor(4) as pool: fresh = list(pool.map(lambda a: home(*a), pairs))
for i, w in enumerate((None, *WRITERS)):
    s = t.speed(*fresh[2 * i:2 * i + 2]); say("time" + (f" {w}" if w else ""), **{"ms r": s["ms"], "ms t": s["ms with words"], "ms more": s["difference"], "longer texts": s["longer"]})
a, b = fresh[6:]; long = ((" ".join(x["request"] for x in asks) + " Größe – naïve, ") * 9)[:40000]; q = {}
for i in range(3):          # a session's first request takes longer than its later ones: each kind by itself, the best of three
    for kind in ("first", "later"):
        for arm, h in (("r", a), ("t", b)): s = time.perf_counter(); h.ask(long, f"long-{i}", LANG="en_US.UTF-8", LC_ALL="en_US.UTF-8"); q.setdefault((kind, arm), []).append(time.perf_counter() - s)
for kind in ("first", "later"): say(f"long {kind}", letters=len(long), **{f"s {arm}": round(min(q[kind, arm]), 2) for arm in "rt"})
topic = sorted(notes)[0]; ms = {"r": [], "t": []}          # saving a note beside the 120 others, which writes the index anew: 24 pairs, each version first in half of them
for i in range(24):
    for arm, h in ((("r", a), ("t", b)), (("t", b), ("r", a)))[i % 2]:
        s = time.perf_counter(); out = h.note(topic, f"Made-up fact number {i} for the clock", "--with", t.read("eight-opus.json")[topic][i % 4]); ms[arm].append((time.perf_counter() - s) * 1000); assert out.startswith("Saved:"), out[:200]
say("time to save", **{f"ms {arm}": round(statistics.median(v)) for arm, v in ms.items()}, **{"ms more": round(statistics.median(y - x for x, y in zip(ms["r"], ms["t"])))})
shutil.rmtree(TMP, ignore_errors=True)
