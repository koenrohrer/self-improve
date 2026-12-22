"""Experiment 244: is a note found when the request says it in other words, and are ordinary requests left alone? python3 -I E244-probe.py <plugin of r> <plugin of s>, from the top of the repo, with SEED. Prints counts and times only.
s is the smaller version; v, the fuller one, is made of it with E244-fuller.patch. All get the same 120 notes in homes of their own, s and v also with the words of each writer, and are asked the same 260 requests. SEED puts the topics in another order, which decides between topics that fit equally well."""
import json, os, shutil, subprocess, sys, tempfile, time
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor
sys.dont_write_bytecode = True; DEV = Path(sys.argv[2]).resolve().parent / "dev"; HERE = Path(__file__).resolve().parent; sys.path[:0] = [str(DEV), str(DEV / "meaning")]
import test_meaning as t
SEED = int(os.environ.get("SEED", "1")); t.SET = HERE / "E244-set"
TMP = Path(tempfile.mkdtemp(prefix="mng-")).resolve(); PLUG = {}
for arm, src in zip("rsv", [*sys.argv[1:3], sys.argv[2]]):          # all versions with one date on every file
    PLUG[arm] = TMP / f"plugin-{arm}"; shutil.copytree(src, PLUG[arm])
    if arm == "v": subprocess.run(["git", "init", "-q", "."], cwd=PLUG[arm], check=True); subprocess.run(["git", "-c", "core.autocrlf=false", "apply", str(HERE / "E244-fuller.patch")], cwd=PLUG[arm], check=True); assert (PLUG[arm] / "hooks/lib/related.sh").read_bytes() != (PLUG["s"] / "hooks/lib/related.sh").read_bytes()
    for p in [PLUG[arm], *PLUG[arm].rglob("*")]: os.utime(p, (1.7e9, 1.7e9))
def say(part, **k): print(json.dumps({"part": part, "seed": SEED, **k}), flush=True)
def home(arm, w=None): return t.filled(PLUG[arm], w and t.read(f"words-{w}.json"), SEED)
notes, asks = t.read("notes.json"), t.read("requests.json"); topics = set(notes); writers = sorted(f.stem[6:] for f in t.SET.glob("words-*.json"))
say("set", topics=len(topics), notes=sum(map(len, notes.values())), requests=len(asks), **{"ordinary requests": len(t.read("ordinary.json")), "requests that share a word": sum(bool(t.shared(a["request"], a["topic"], notes[a["topic"]][a["note"]])) for a in asks)})
arms = [("r", "r", None)] + [(a, a, None) for a in "sv"] + [(f"{a} {w}", a, w) for a in "sv" for w in writers]
with ThreadPoolExecutor(4) as pool: homes = list(pool.map(lambda a: home(*a[1:]), arms))
def counts(x): return x[0], t.score(x[1], topics)
with ThreadPoolExecutor(2) as pool: scores = list(pool.map(counts, zip([a[0] for a in arms], homes)))
for a, s in scores: say("counts " + a, **{k: s[k] for k in ("found", "ordinary", "same", "beside", "wrong")})
for new in "sv":          # for the times, two by two: fresh homes, because what the hook has seen before costs time too
    pairs = [("r", None), (new, None), ("r", None), (new, "opus"), ("r", None), (new, "sonnet"), ("r", None), (new, "opus")]
    with ThreadPoolExecutor(4) as pool: fresh = list(pool.map(lambda a: home(*a), pairs))
    for i, w in enumerate((None, "opus", "sonnet")):
        s = t.speed(*fresh[2 * i:2 * i + 2]); say("time " + new + (f" {w}" if w else ""), **{"ms r": s["ms"], "ms new": s["ms with words"], "ms more": s["difference"], "longer texts": s["longer"]})
    a, b = fresh[6:]; long = (" ".join(x["request"] for x in asks) + " Größe – naïve, ") * 9; long = long[:40000]; q = {}
    for i in range(3):          # a session's first request takes longer than its later ones: each kind by itself, the best of three
        for kind in ("first", "later"):
            for arm, h in (("r", a), ("new", b)): s = time.perf_counter(); out = h.ask(long, f"long-{i}", LANG="en_US.UTF-8", LC_ALL="en_US.UTF-8"); q.setdefault((kind, arm), []).append(time.perf_counter() - s); assert out.strip(), "no answer"
    for kind in ("first", "later"): say(f"long {new} {kind}", letters=len(long), **{f"s {arm}": round(min(q[kind, arm]), 2) for arm in ("r", "new")}, **{f"s {arm} at most": round(max(q[kind, arm]), 2) for arm in ("r", "new")})
shutil.rmtree(TMP, ignore_errors=True)
