"""Is a note found when the request says it in other words, and are ordinary requests left alone? python3 -I probe.py <plugin of r> <plugin of s>, from the top of the repo, with SEED, and R and V, the two commits. Prints counts and times only.
r is the joint state without this draft, s the same with it (v in the list of the round). Both get the same 120 notes in homes of their own. r has the two lists of words it asks Claude for, s the eight requests it asks for, both by the same two writers; "s, lists of r" is s with r's lists, as after an update. SEED puts the topics in another order, which decides between topics that fit equally well."""
import json, os, shutil, subprocess, sys, tempfile, time
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor
sys.dont_write_bytecode = True; DEV = Path("dev").resolve(); HERE = Path(__file__).resolve().parent; sys.path[:0] = [str(DEV), str(DEV / "meaning")]
import test_meaning as t
SEED = int(os.environ.get("SEED", "1")); t.SET = HERE / "set"
TMP = Path(tempfile.mkdtemp(prefix="mng-")).resolve(); PLUG = {}
for arm, src in zip("rs", sys.argv[1:3]):          # both versions with one date on every file
    PLUG[arm] = TMP / f"plugin-{arm}"; shutil.copytree(src, PLUG[arm])
    for p in [PLUG[arm], *PLUG[arm].rglob("*")]: os.utime(p, (1.7e9, 1.7e9))
def say(part, **k): print(json.dumps({"part": part, "seed": SEED, **k}), flush=True)
def home(arm, w=None, kind=None): return t.filled(PLUG[arm], w and t.read(f"{kind or {'r': 'lists', 's': 'words'}[arm]}-{w}.json"), SEED)
notes, asks = t.read("notes.json"), t.read("requests.json"); topics = set(notes); writers = sorted(f.stem[6:] for f in t.SET.glob("words-*.json"))
say("set", topics=len(topics), notes=sum(map(len, notes.values())), requests=len(asks), **{"ordinary requests": len(t.read("ordinary.json")), "longer ordinary requests": len(t.read("ordinary-opus.json")), "requests that share a word": sum(bool(t.shared(a["request"], a["topic"], notes[a["topic"]][a["note"]])) for a in asks)})
parts = [PLUG["s"] / "hooks/si.sh", *(PLUG["s"] / "hooks/lib").glob("*.sh")]
say("version", r=os.environ["R"], v=os.environ["V"], **{"the checkout has v's plugin": subprocess.run(["git", "diff", "--quiet", os.environ["V"], "--", "plugin"]).returncode == 0, "lines of the longest part": max(len(p.read_text(encoding="utf-8").splitlines()) for p in parts)})
arms = [("r", "r"), ("s", "s")] + [(f"{a} {w}", a, w) for w in writers for a in "rs"] + [(f"s, lists of r, {w}", "s", w, "lists") for w in writers]
with ThreadPoolExecutor(4) as pool: homes = list(pool.map(lambda a: home(*a[1:]), arms))
def counts(x): return x[0], t.score(x[1])
with ThreadPoolExecutor(2) as pool: scores = list(pool.map(counts, zip([a[0] for a in arms], homes)))
for a, s in scores: say("counts " + a, **{k: v for k, v in s.items() if not k.startswith("of")})
for new in "s":          # for the times, two by two: fresh homes, because what the hook has seen before costs time too
    pairs = [("r", None), (new, None), ("r", "opus"), (new, "opus"), ("r", "sonnet"), (new, "sonnet"), ("r", "opus"), (new, "opus")]
    with ThreadPoolExecutor(4) as pool: fresh = list(pool.map(lambda a: home(*a), pairs))
    for i, w in enumerate((None, "opus", "sonnet")):
        s = t.speed(*fresh[2 * i:2 * i + 2]); say("time " + new + (f" {w}" if w else ""), **{"ms r": s["ms"], "ms new": s["ms with words"], "ms more": s["difference"], "longer texts": s["longer"]})
    a, b = fresh[6:]; long = (" ".join(x["request"] for x in asks) + " Größe – naïve, ") * 9; long = long[:40000]; q = {}
    for i in range(3):          # a session's first request takes longer than its later ones: each kind by itself, the best of three
        for kind in ("first", "later"):
            for arm, h in (("r", a), ("new", b)): s = time.perf_counter(); out = h.ask(long, f"long-{i}", LANG="en_US.UTF-8", LC_ALL="en_US.UTF-8"); q.setdefault((kind, arm), []).append(time.perf_counter() - s)
    for kind in ("first", "later"): say(f"long {new} {kind}", letters=len(long), **{f"s {arm}": round(min(q[kind, arm]), 2) for arm in ("r", "new")}, **{f"s {arm} at most": round(max(q[kind, arm]), 2) for arm in ("r", "new")})
shutil.rmtree(TMP, ignore_errors=True)
