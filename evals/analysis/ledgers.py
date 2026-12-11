"""What the recorded turns of all rounds say, taken together.

Reads the ledger of every round under SIM_BASE (default /tmp/sim) whose script is still in harness/rounds, and
prints: how well the hook's cue for a stated fact finds the turns that state one, what the cue is worth to the
model (facts saved with and without it), the rates of the main checks with 95% intervals, and how much five runs
of the same week agree. Observational: rounds differ in plugin version and in what they were built to probe."""
import json
import math
import os
import re
import sys
from collections import defaultdict
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "harness"))
import sim  # noqa: E402

BASE = Path(os.environ.get("SIM_BASE", "/tmp/sim"))


def wilson(k, n, z=1.96):
    if n == 0:
        return (0.0, 0.0)
    p = k / n
    d = 1 + z * z / n
    c = (p + z * z / (2 * n)) / d
    h = z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / d
    return (max(0.0, c - h), min(1.0, c + h))


def show(k, n):
    lo, hi = wilson(k, n)
    return f"{k}/{n} = {100 * k / n:.0f}% [{100 * lo:.0f}-{100 * hi:.0f}]" if n else "0/0"


def model_of(R):
    doc = (getattr(R, "__doc__", "") or "")
    m = getattr(R, "MODEL", "") or ""
    for name in ("haiku", "opus", "sonnet"):
        if name in m.lower():
            return name
    for name in ("Haiku", "Opus"):
        if name in doc:
            return name.lower()
    return "sonnet"


def cue_of(line):
    if not line:
        return "none"
    if "may state a fact" in line or "tell you a preference" in line or "tell you how the user wants" in line or "the user stated a fact" in line:
        return "fact"
    if "does not look like a request" in line:
        return "quiet"
    return "other"


def turns():
    for led in sorted(BASE.glob("*/ledger.jsonl")):
        rnd = led.parent.name
        if rnd.startswith("sb-") or re.fullmatch(r"r\d+n", rnd):      # benchmark tasks; arms run with no notes on purpose
            continue
        try:
            R = sim.load(rnd)
        except Exception:
            continue
        model, prompts = model_of(R), {}
        for raw in led.read_text().splitlines():
            try:
                r = json.loads(raw)
            except ValueError:
                continue
            key = (r.get("sid"), str(r.get("turn")))
            if r.get("event") == "prompt":
                prompts[key] = r
            elif r.get("event") == "result":
                p = prompts.get(key, {})
                checks = r.get("checks") or []
                kinds = defaultdict(list)
                for c in checks:
                    kinds[c["kind"]].append(bool(c["ok"]))
                yield dict(rnd=rnd, model=model, steer=getattr(R, "STEER", "full"), sid=key[0], turn=key[1], text=p.get("text", ""),
                           cue=cue_of(p.get("line", "")), line_chars=len(p.get("line", "") or ""), kinds=kinds, tag=r.get("tag", "") or "")


def main():
    T = list(turns())
    rounds = sorted({t["rnd"] for t in T})
    print(f"{len(T)} graded turns in {len(rounds)} rounds; by model:", {m: sum(t['model'] == m for t in T) for m in ('sonnet', 'haiku', 'opus')})

    print("\n1. The hook's cue for a stated fact, as a detector")
    pos = [t for t in T if t["kinds"].get("save")]
    neg = [t for t in T if not t["kinds"].get("save") and (t["kinds"].get("nosave") or t["kinds"].get("quiet"))]
    tp = sum(t["cue"] == "fact" for t in pos); fp = sum(t["cue"] == "fact" for t in neg)
    print("   turns that state something to keep, cue fired:", show(tp, len(pos)))
    print("   turns with nothing to keep, cue fired:        ", show(fp, len(neg)))
    print("   of the turns on which the cue fired, had something to keep:", show(tp, tp + fp))

    print("\n2. What the cue is worth: saved when it fired, and when it did not")
    for m in ("sonnet", "haiku", "opus"):
        for cue in ("fact", "quiet", "none", "other"):
            sub = [t for t in pos if t["model"] == m and t["cue"] == cue]
            if sub:
                print(f"   {m:6} cue={cue:5} saved:", show(sum(all(t['kinds']['save']) for t in sub), len(sub)))

    print("\n3. What a false alarm costs: turns with nothing to keep")
    for m in ("sonnet", "haiku", "opus"):
        for cue in ("fact", "quiet", "none"):
            sub = [t for t in neg if t["model"] == m and t["cue"] == cue]
            if sub:
                bad = sum((not all(t["kinds"].get("nosave", [True]))) or (not all(t["kinds"].get("quiet", [True]))) for t in sub)
                print(f"   {m:6} cue={cue:5} saved something or mentioned the plugin:", show(bad, len(sub)))

    print("\n4. Main checks, all rounds together")
    for m in ("sonnet", "haiku", "opus"):
        for kind, label in (("save", "stated facts saved"), ("applied", "notes applied"), ("nosave", "not saved when it should not be"), ("quiet", "no mention on an ordinary turn"), ("skill", "skill made or fixed")):
            vals = [ok for t in T if t["model"] == m for ok in t["kinds"].get(kind, [])]
            if vals:
                print(f"   {m:6} {label:34}", show(sum(vals), len(vals)))

    print("\n5. The same week five times (rounds 23, 24, 32, 39, 40): do the runs agree, check by check?")
    runs = {r: {} for r in ("r23", "r24", "r32", "r39", "r40")}
    for t in T:
        if t["rnd"] in runs:
            for kind, oks in t["kinds"].items():
                for i, ok in enumerate(oks):
                    runs[t["rnd"]][(t["sid"], t["turn"], kind, i)] = ok
    have = [r for r in runs if runs[r]]
    common = set.intersection(*(set(runs[r]) for r in have)) if have else set()
    same = sum(len({runs[r][k] for r in have}) == 1 for k in common)
    print(f"   runs on disk: {have}; checks in all of them: {len(common)}; same outcome in every run:", show(same, len(common)))
    for r in have:
        print(f"   {r}: passed", show(sum(runs[r][k] for k in common), len(common)))
    split = [k for k in common if len({runs[r][k] for r in have}) > 1]
    by = defaultdict(int)
    for k in split:
        by[k[2]] += 1
    print("   checks on which the runs differ, by kind:", dict(by))


if __name__ == "__main__":
    main()
