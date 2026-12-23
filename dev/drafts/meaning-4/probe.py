"""Is a note found when the request says it in other words, and are ordinary requests left alone? python3 -I probe.py <plugin of r> <plugin of s>, from the top of the repo, with SEED, and R and V, the two commits. Prints counts and times only.
r is 0.2.134, s the same with this change. Both get the same 120 notes in homes of their own: r with the eight requests it asks for, s with the twelve it asks for, by the same two writers; "s, eight" is s with what r had kept, as after an update.
SEED puts the topics in another order, which decides between topics that fit equally well. TRIAL=1 takes the set the rule was chosen on (dev/meaning and tune/) in place of a held-back one; else SET_DIR names the folder beside this file, set (the first count) or set2 (the second)."""
import json, os, shutil, statistics, subprocess, sys, tempfile, time
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor
sys.dont_write_bytecode = True; DEV = Path("dev").resolve(); HERE = Path(__file__).resolve().parent; sys.path[:0] = [str(DEV), str(DEV / "meaning")]
import test_meaning as t
SEED, TRIAL = int(os.environ.get("SEED", "1")), bool(os.environ.get("TRIAL")); FROM = os.environ.get("SET_DIR", "set"); WRITERS = ("opus", "sonnet")
TMP = Path(tempfile.mkdtemp(prefix="mng-")).resolve(); PLUG = {}
t.SET = TMP / "set"; shutil.copytree(DEV / "meaning" if TRIAL else HERE / FROM, t.SET)
if TRIAL:
    for w in WRITERS: shutil.copy(HERE / f"tune/eight-{w}.json", t.SET); (t.SET / f"words-{w}.json").rename(t.SET / f"twelve-{w}.json")
for arm, src in zip("rs", sys.argv[1:3]):          # both versions with one date on every file
    PLUG[arm] = TMP / f"plugin-{arm}"; shutil.copytree(src, PLUG[arm])
    for p in [PLUG[arm], *PLUG[arm].rglob("*")]: os.utime(p, (1.7e9, 1.7e9))
def say(part, **k): print(json.dumps({"part": part, "seed": SEED, "trial": TRIAL, **k}), flush=True)
def words(kind, w): return t.read(f"twelve-{w}.json") if kind == "twelve" else {n: [t.before(x) for x in v] for n, v in t.read(f"eight-{w}.json").items()}
def home(arm, w=None, kind=None): return t.filled(PLUG[arm], w and words(kind or {"r": "eight", "s": "twelve"}[arm], w), SEED)
notes, asks, by2 = t.read("notes.json"), t.read("requests.json"), t.read("requests-sonnet.json")
say("set", folder="dev/meaning" if TRIAL else FROM, topics=len(notes), notes=sum(map(len, notes.values())), requests=len(asks), **{"by the second writer": len(by2), "ordinary requests": len(t.read("ordinary.json")), "longer ordinary requests": len(t.read("ordinary-opus.json")), "that share a word": len(t.read("same-words.json")),
    "requests that share a word": sum(bool(t.shared(a["request"], a["topic"], notes[a["topic"]][a["note"]])) for a in asks + by2),
    **{f"letters a note, {k}, {w}": round(statistics.mean(len(x) for v in t.read(f"{k}-{w}.json").values() for x in v)) for k in ("eight", "twelve") for w in WRITERS},
    "notes without their eight or twelve": sum(len(x.split(" / ")) != n for k, n in (("eight", 8), ("twelve", 12)) for w in WRITERS for v in t.read(f"{k}-{w}.json").values() for x in v)})
parts = [PLUG["s"] / "hooks/si.sh", *(PLUG["s"] / "hooks/lib").glob("*.sh")]
say("version", r=os.environ["R"], v=os.environ["V"], **{"the checkout has v's plugin": subprocess.run(["git", "diff", "--quiet", os.environ["V"], "--", "plugin"]).returncode == 0, "lines of the longest part": max(len(p.read_text(encoding="utf-8").splitlines()) for p in parts)})
arms = [("r", "r"), ("s", "s")] + [(f"{a} {w}", a, w) for w in WRITERS for a in "rs"] + [(f"s, eight, {w}", "s", w, "eight") for w in WRITERS]
with ThreadPoolExecutor(4) as pool: homes = list(pool.map(lambda a: home(*a[1:]), arms))
with ThreadPoolExecutor(2) as pool: scores = list(pool.map(lambda x: (x[0], t.score(x[1])), zip([a[0] for a in arms], homes)))
for a, s in scores: say("counts " + a, **{k: v for k, v in s.items() if not k.startswith("of")})
# For the times, two by two: fresh homes, because what the hook has seen before costs time too
pairs = [("r", None), ("s", None), ("r", "opus"), ("s", "opus"), ("r", "sonnet"), ("s", "sonnet"), ("r", "opus"), ("s", "opus")]
with ThreadPoolExecutor(4) as pool: fresh = list(pool.map(lambda a: home(*a), pairs))
for i, w in enumerate((None, *WRITERS)):
    s = t.speed(*fresh[2 * i:2 * i + 2]); say("time" + (f" {w}" if w else ""), **{"ms r": s["ms"], "ms s": s["ms with words"], "ms more": s["difference"], "longer texts": s["longer"]})
a, b = fresh[6:]; long = ((" ".join(x["request"] for x in asks) + " Größe – naïve, ") * 9)[:40000]; q = {}
for i in range(3):          # a session's first request takes longer than its later ones: each kind by itself, the best of three
    for kind in ("first", "later"):
        for arm, h in (("r", a), ("s", b)): s = time.perf_counter(); h.ask(long, f"long-{i}", LANG="en_US.UTF-8", LC_ALL="en_US.UTF-8"); q.setdefault((kind, arm), []).append(time.perf_counter() - s)
for kind in ("first", "later"): say(f"long {kind}", letters=len(long), **{f"s {arm}": round(min(q[kind, arm]), 2) for arm in "rs"})
topic = sorted(notes)[0]; ms = {"r": [], "s": []}          # saving a note beside the 120 others, which writes the index anew
for i in range(8):
    for arm, h, kind in (("r", a, "eight"), ("s", b, "twelve")):
        s = time.perf_counter(); out = h.note(topic, f"Made-up fact number {i} for the clock", "--with", t.read(f"{kind}-opus.json")[topic][i % 4]); ms[arm].append((time.perf_counter() - s) * 1000); assert out.startswith("Saved:"), out[:200]
say("time to save", **{f"ms {arm}": round(statistics.median(v)) for arm, v in ms.items()})
shutil.rmtree(TMP, ignore_errors=True)
