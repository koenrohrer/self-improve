"""What do three names cost, and how often is the right one among them? python3 -I cost.py <released plugin> <plugin with the change> [set ...], from the top of the repo. No model takes part.
The homes are those of experiment 315 (E315-set/count.py). Both plugins answer the same requests; the answers themselves are compared, nothing is worked out."""
import importlib.util, json, os, re, shutil, statistics, sys, time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
sys.dont_write_bytecode = True
f = Path("evals/analysis/experiments/300-399/E315-set/count.py"); src = f.read_text(encoding="utf-8").rsplit("\nmain()\n", 1)[0]
C = importlib.util.module_from_spec(importlib.util.spec_from_loader("count315", None)); exec(compile(src, str(f), "exec"), C.__dict__); t = C.t
OLD, NEW = (Path(x).resolve() for x in sys.argv[1:3]); SETS = sys.argv[3:] or ["262", "272", "273", "280"]
NEAR = re.compile(r" Nearest by their words, and perhaps none of them fits: ([a-z0-9-]+(?:, [a-z0-9-]+)*)\.")
clean = lambda x, h: x.replace(h.plugin.as_posix(), "")
for size in (30, 60):
    c = dict.fromkeys(("requests", "nothing named", "with names", "right among them", "ordinary", "ordinary with names", "names on them", "anything else changed"), 0); letters, ms = [], []
    for s in SETS:
        need = [(a["topic"], a["request"]) for n in ("requests.json", "requests-sonnet.json") for a in C.load(s, n)]; plain = [(None, x) for n in ("ordinary.json", "ordinary-opus.json") for x in C.load(s, n)]
        for by in ("opus", "sonnet"):
            a = C.home(OLD, s, size, by); shutil.rmtree(t.SET); b = C.home(NEW, s, size, by); every = need + plain
            with ThreadPoolExecutor(4) as pool: said = list(pool.map(lambda x: [clean(h.ask(x[1][1], f"s{x[0]}"), h) for h in (a, b)], enumerate(every)))
            for (topic, _), (old, new) in zip(every, said):
                m = NEAR.search(new); names = m.group(1).split(", ") if m else []; c["anything else changed"] += NEAR.sub("", new) != old
                if m: letters.append(len(m.group(0)))
                if topic: c["requests"] += 1; c["nothing named"] += not t.NAMED.search(old); c["with names"] += bool(m); c["right among them"] += topic in names
                else: c["ordinary"] += 1; c["ordinary with names"] += bool(m); c["names on them"] += len(names)
            for i, (_, x) in enumerate(plain[::10] if by == "opus" else []):          # one at a time, in turn, the best of three
                d = []
                for r in range(3):
                    for h in ((a, b), (b, a))[r % 2]: q = time.perf_counter(); h.ask(x, f"t{i}"); d.append((h is b, (time.perf_counter() - q) * 1000))
                ms.append(min(v for k, v in d if k) - min(v for k, v in d if not k))
            shutil.rmtree(a.dir); shutil.rmtree(b.dir); shutil.rmtree(t.SET)
    print(json.dumps({"topics": size, **c, "letters more, median and most": [statistics.median(letters), max(letters)], "ms more, median": round(statistics.median(ms), 1)}), flush=True)
