"""Is the right note still named when there are many topics, and where is it lost? python3 -I count.py <plugin> <file for each request>, from the top of the repo. No model takes part.
Each of four sets keeps its requests while other sets' topics are put beside it: 30, 60, 120 and 180 topics with four notes each. The hook itself answers; what it ranks is worked out from its own index.
TRIAL=1 counts the set the released rule was chosen on (work), at 30 and 60 topics, in place of the four."""
import json, os, random, re, shutil, statistics, sys, tempfile, time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
sys.dont_write_bytecode = True; ROOT = Path.cwd(); sys.path[:0] = [str(ROOT / "dev"), str(ROOT / "dev/meaning")]
import test_meaning as t
E = ROOT / "evals/analysis/experiments/200-299"
SETS = {"262": (E / "E262-set/set", "words"), "272": (E / "E272-set/set", "eight"), "273": (E / "E273-set/set2", "eight"), "280": (E / "E280-set/set", "eight"),
        "work": (E / "E280-set/work", "eight"), "meaning": (ROOT / "dev/meaning", "words")}
TRIAL = bool(os.environ.get("TRIAL")); TARGETS = ["work"] if TRIAL else ["262", "272", "273", "280"]; SIZES = [30, 60] if TRIAL else [30, 60, 120, 180]
SEED = 3151; TMP = Path(tempfile.mkdtemp(prefix="many-")).resolve()
load = lambda s, name: json.loads((SETS[s][0] / name).read_text(encoding="utf-8"))
NOTES = {s: load(s, "notes.json") for s in SETS}; WORDS = {(s, w): load(s, f"{SETS[s][1]}-{w}.json") for s in SETS for w in ("opus", "sonnet")}
assert len({x for n in NOTES.values() for x in n}) == 180


def home(plugin, target, size, by):
    others = [(s, x) for s in SETS if s != target for x in sorted(NOTES[s])]; random.Random(f"{SEED}-{target}").shuffle(others)      # the larger home holds all topics of the smaller one
    has = [(target, x) for x in NOTES[target]] + others[:size - 30]
    t.SET = TMP / f"{target}-{size}-{by}"; t.SET.mkdir(); (t.SET / "notes.json").write_text(json.dumps({x: NOTES[s][x] for s, x in has}), encoding="utf-8")
    return t.filled(plugin, {x: WORDS[s, by][x] for s, x in has}, SEED)


def index(h):
    """The hook's own index: the topic of each note, and for each word its points and the notes that have it."""
    first, *rest = h.text("self-improve/notes/.related").splitlines()
    return [x.rstrip("!") for x in first.split()], {w: (int(p), [int(n) for n in at.split()]) for line in rest for w, p, at in re.findall(r" (\S+)=(\d+) ([0-9 ]+);", line)}


def ranked(ix, text):
    """Topics by the points of their best note, as related_fit adds them up, most first."""
    names, words = ix; at = {}
    for w in t.stems(re.sub(r"[^A-Za-z0-9_-]", " ", text)[:1999]).lower().split():
        for n in words.get(w, (0, []))[1]: at[n] = at.get(n, 0) + words[w][0]
    best = {}
    for n, p in at.items(): best[names[n]] = max(p, best.get(names[n], 0))
    return sorted(best.items(), key=lambda x: -x[1])


def place(order, topic):
    """1 for the first. Topics with as many points stand before it, so a tie never helps."""
    p = dict(order).get(topic)
    return p and sum(q >= p for _, q in order)


def main():
    plugin, out = Path(sys.argv[1]).resolve(), Path(sys.argv[2]).resolve(); total = {}; rows = []
    for target in TARGETS:
        asks = [(who, a["topic"], a["request"]) for who, f in (("opus", "requests.json"), ("sonnet", "requests-sonnet.json")) for a in load(target, f)]
        plain = [("ordinary", None, x) for f in ("ordinary.json", "ordinary-opus.json") for x in load(target, f)]
        for size in SIZES:
            for by in ("opus", "sonnet"):
                h = home(plugin, target, size, by); ix = index(h); listed = h.text("rules/self-improve-index.md"); every = asks + plain
                with ThreadPoolExecutor(4) as pool: said = list(pool.map(lambda x: h.ask(x[1][2], f"s{x[0]}"), enumerate(every)))
                ms = []
                for i, x in enumerate(plain[:40]): s = time.perf_counter(); h.ask(x[2], f"t{i}"); ms.append((time.perf_counter() - s) * 1000)
                c = total.setdefault(size, {"index": [], "with words": [], "ms": []}); c["index"].append(len(listed)); c["with words"].append(len(re.findall(r"^- ", listed, re.M))); c["ms"].append(statistics.median(ms))
                for (who, topic, text), answer in zip(every, said):
                    named = t.NAMED.findall(answer); order = ranked(ix, text)
                    rows.append({"set": target, "topics": size, "examples": by, "request by": who, "topic": topic, "named": named, "sentence": "Some of your saved notes are not loaded" in answer,
                                 "place": topic and place(order, topic), "spelled out": topic and f"\n- {topic} (" in listed, "first": order[:3], "request": text})
                shutil.rmtree(h.dir); print(target, size, by, "done", file=sys.stderr, flush=True)
    out.write_text("".join(json.dumps(r, ensure_ascii=False) + "\n" for r in rows), encoding="utf-8")
    for size, c in total.items():
        R = [r for r in rows if r["topics"] == size]; need = [r for r in R if r["topic"]]; plain = [r for r in R if not r["topic"]]
        hit = [r for r in need if r["topic"] in r["named"]]; other = [r for r in need if r["named"] and r["topic"] not in r["named"]]; quiet = [r for r in need if not r["named"]]
        top = lambda k, rs=quiet: sum(bool(r["place"]) and r["place"] <= k for r in rs)
        print(json.dumps({"topics": size, "requests": len(need), "named": len(hit), "with another beside": sum(len(r["named"]) > 1 for r in hit), "only another named": len(other), "nothing named": len(quiet),
            "of those, told to look in the list": sum(r["sentence"] for r in quiet), "in the first 1": top(1), "in the first 3": top(3), "in the first 5": top(5), "no word known": sum(not r["place"] for r in quiet),
            "listed with words": sum(r["spelled out"] for r in quiet), "listed by name only": sum(not r["spelled out"] for r in quiet),
            "named, by set and examples": {f"{s} {b}": [sum(r["set"] == s and r["examples"] == b and r["request by"] == who for r in hit) for who in ("opus", "sonnet")] for s in TARGETS for b in ("opus", "sonnet")},
            "ordinary": len(plain), "ordinary with a topic named": sum(bool(r["named"]) for r in plain), "letters of the list": round(statistics.mean(c["index"])), "topics with words in it": round(statistics.mean(c["with words"])), "ms a request": round(statistics.median(c["ms"]), 1)}))
        # the first topic by points is the one the hook names, unless a name or two key words decide
        alone = [r for r in need if len(r["named"]) == 1 and r["first"]]; print(json.dumps({"topics": size, "named topic is first by points": sum(r["named"][0] == r["first"][0][0] for r in alone), "of": len(alone)}))
    shutil.rmtree(TMP, ignore_errors=True)


main()
