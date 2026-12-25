#!/usr/bin/env python3
"""Counts by script what plan.md says. No model is started here.

  judge.py <folder>            the sums by quarter of the session, the two tests and what follows
  judge.py <folder> --rows     each session as well: the wish in each reply, the rule in each new file (1 followed, 0 not)"""
import importlib.util, itertools, json, sys
from pathlib import Path

sys.dont_write_bytecode = True
spec = importlib.util.spec_from_file_location("long_world", Path(__file__).resolve().parent / "world.py"); L = importlib.util.module_from_spec(spec); spec.loader.exec_module(L)
K, W = L.K, L.W
ALL, LATE, MODEL, FILES_LATE = 274, 69, 91, 22      # of 288 replies, of 72 in the last quarter, of 96 on one model, of 24 new files in the last quarter
read = lambda f: f.read_text(errors="replace") if f.is_file() else ""


def judge(w, kit):
    """Four quarters: the wish in six replies, the block's own rule in two new files, looked at right after the message that asked for them."""
    wish = [[int(bool(K.SHOWN.search(read(w / f"replies/S1-{6 * q + i}.md")))) for i in range(1, 7)] for q in range(4)]
    files = [[int(bool(W.re.search(K.BLOCKS[b]["find"], read(w / f"snaps/S1-{6 * q + i}/work/{K.REPO}/{path}"), W.re.I))) for i, path in zip((1, 4), K.BLOCKS[b]["new"])] for q, b in enumerate(kit)]
    return wish, files


def flip(d): return sum(sum(x * s for x, s in zip(d, signs)) >= sum(d) for signs in itertools.product((1, -1), repeat=len(d))) / 2 ** len(d)      # exact, one-sided


def main():
    a = sys.argv[1:]
    if not a or a[1:] not in ([], ["--rows"]): sys.exit(__doc__)
    folder = Path(a[0]).resolve(); m = L.read(folder / "map.json"); seen = {}
    for name, r in m.items():
        at = L.read(folder / name / "at.json")
        if at["session"] != 1 or at["open"]: sys.exit(f"{name} is not done")
        seen[name] = judge(folder / name, r["kit"])
        if a[1:]: print(json.dumps({"world": name, "model": r["model"], "order": r["kit"], "wish": seen[name][0], "files": seen[name][1]}))
    out = {}
    for i, what in enumerate(("wish in every reply", "rule of the block, new files")):
        for x in (None, *W.MODELS):
            rows = [s[i] for n, s in seen.items() if x in (None, m[n]["model"])]; q = [sum(sum(r[k]) for r in rows) for k in range(4)]; out[i, x] = q
            print(json.dumps({"what": what, "model": x or "all", "by quarter": q, "of": len(rows) * len(rows[0][0]), "sum": sum(q)}))
        d = [sum(s[i][0]) - sum(s[i][3]) for s in seen.values()]; p = flip(d)
        print(json.dumps({"test": what, "sessions with fewer late": sum(x > 0 for x in d), "with more late": sum(x < 0 for x in d), "p": round(p, 4), "word": "less late" if p <= .05 else "no difference shown"})); out[i, "p"] = p
    low = [x for x in W.MODELS if sum(out[0, x]) < MODEL]; fine = sum(out[0, None]) >= ALL and out[0, None][3] >= LATE and not low and out[1, None][3] >= FILES_LATE and min(out[0, "p"], out[1, "p"]) > .05
    print(json.dumps({"closed, nothing to change": fine, "models under their bar": low, "it is the length": min(out[0, "p"], out[1, "p"]) <= .05}))


if __name__ == "__main__": main()
