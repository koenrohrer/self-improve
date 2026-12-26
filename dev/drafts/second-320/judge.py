#!/usr/bin/env python3
"""Judges experiment 320 by the conditions of plan.md: judge.py <folder with one log per job>. SEEDS="1 2 3" for a trial. A line that is missing or broken is a NO."""
import json, os, re, sys
from pathlib import Path
SEEDS = os.environ.get("SEEDS", "9221 9222 9223").split(); SYSTEMS = ["ubuntu-26.04", "macos-15", "windows-2025"]; WORDS = "trial" if "SEEDS" in os.environ else "counted"; failed = []
LOGS = {re.sub(r"^-?\d+_|\.(txt|log)$", "", f.name): f.read_text(encoding="utf-8", errors="replace") for f in Path(sys.argv[1]).iterdir() if f.is_file()}
EXPLAINED = set()      # none read yet; those of experiment 293 are refused by r too
PARTS = ("behind a path", "in round brackets", "older secrets", "an id", "kept", "repo"); X, broken = [], []
for o in SYSTEMS:
    engines = ["bash"] + (["powershell", "pwsh"] if o.startswith("windows") else []); want = [(p, e) for e in engines for p in PARTS] + [("time", None)] * 3 + [("control", None)] * 2
    for s in SEEDS:
        l = [json.loads(q[q.index('{"part"'):]) for q in LOGS.get(f"e320 ({o}, {s})", "").splitlines() if '{"part"' in q]
        if [(d["part"], d.get("engine")) for d in l] != want or any(str(d["seed"]) != s or d.get("set", WORDS if d["part"] == "control" else None) != WORDS for d in l): broken.append(f"{o} {s}: {len(l)} lines of {len(want)}")
        X += [(f"{o} {s} {d.get('engine', '')}".strip(), d) for d in l]
def part(*p): return [(w, d) for w, d in X if d["part"] in p]
def say(n, text, wrong, base=None):
    wrong = (broken if base is None else base) + wrong; failed.extend([n] if wrong else []); print(f"condition {n}: {'NO' if wrong else 'yes'}, {text}" + (f"; {len(wrong)} wrong: " + " | ".join(wrong[:6]) if wrong else ""))
total = lambda p, k: sum(d["refused"][k] for _, d in part(p)); of = lambda p: sum(d["of"] for _, d in part(p))
say(1, "; ".join(f"of {of(p)} secrets {p} r stops {total(p, 'r')}, v {total(p, 'v')}" for p in PARTS[:2]), [f"{w}, {d['part']}: {d['refused']['v']} of {d['of']}, {d['refused']['let through by v']}" for w, d in part(*PARTS[:2]) if d["refused"]["v"] < 0.95 * d["of"]])
say(2, f"secrets stopped by r and not by v: {sum(d['refused']['only r'] for _, d in part(*PARTS[:3]))} of {sum(d['of'] for _, d in part(*PARTS[:3]))}", [f"{w}, {d['part']}: {d['refused']['only r']}" for w, d in part(*PARTS[:3]) if d["refused"]["only r"]])
say(3, "harmless, refused by v and not by r: " + ", ".join(f"{p} {total(p, 'only v')} of {of(p)}" for p in PARTS[3:]), [f"{w}, {d['part']}: {d['refused']['which only v']}" for w, d in part(*PARTS[3:]) if d["refused"]["only v"]])
got, wrong, told = {}, [], []
for h in ("held", "tune"):
    t = re.sub(r"(?m)^\S+Z ", "", LOGS.get(f"e320-creddata ({h})", "")); arms = dict(re.findall(r"(?ms)^ARM (\w)\s*\n(.*?)(?=^ARM |\Z)", t))
    for a in "rv":
        m = re.search(r"caught +(\d+) of (\d+)", arms.get(a, "")), re.search(r"false alarms (\d+) of (\d+)", arms.get(a, "")); got[h, a] = [int(x.group(1)) for x in m] + [int(x.group(2)) for x in m] if all(m) else None
    r, v = got[h, "r"], got[h, "v"]
    if not r or not v or r[2:] != v[2:] or r[3] < 15000: wrong.append(f"{h}: no result")
    else:
        new = re.findall(r"(?m)^DIFFERS (\w) refuses (\w) .*?(data/\S+ \d+)", t); extra = [w for a, truth, w in new if a == "v" and truth == "F"]; told.extend(f"{w} {'explained' if w in EXPLAINED else 'NEW'}" for w in extra)
        wrong += [f"{h}: {w}" for w in extra if w not in EXPLAINED] + [f"{h}: only r refuses {w}" for a, _, w in new if a == "r"]
        if not re.search(rf"(?m)^DONE {h} \d+", t) or v[1] - r[1] != len(extra) or v[0] - r[0] != sum(a == "v" and truth == "T" for a, truth, _ in new): wrong.append(f"{h}: the list of lines does not fit the counts: caught {r[0]} to {v[0]}, false alarms {r[1]} to {v[1]}, {len(new)} lines")
say(4, "CredData, [caught, false alarms, of, of]: " + ", ".join(f"{h} {a} {g}" for (h, a), g in got.items()) + "; false alarms of v alone: " + (", ".join(told) or "none"), wrong, [])
T = [(w, d["what"], d["v_less_r"], 5 if "windows" in w else 1) for w, d in part("time") if "30 KB" not in d["what"]]
C = {(w, d["what"]): d for w, d in part("control")}; ctl = [(w, d["r"], d["median of the differences"], C.get((w, "same as r less r"), {}).get("median of the differences", 9e9)) for (w, x), d in C.items() if x == "v less r"]      # the last: how far r lies from itself in that run
say(5, "v less r, at most: " + ", ".join(f"{k} {max(m for _, x, m, _ in T if x == k)} ms" for k in dict.fromkeys(x for _, x, _, _ in T)), [f"{w}, {k}: {m} ms" for w, k, m, l in T if m > l] + [f"{w}, lines with ids and paths: {m} ms of {r}" for w, r, m, _ in ctl if m > .02 * r] + [f"{w}: r differs from itself by {s} ms of {r}, nothing can be told" for w, r, _, s in ctl if abs(s) > .02 * r])
for w, r, m, s in ctl: print(f"   {w}: lines with ids and paths, of {r} ms: v less r {m} ({100 * m / r:.2f}%), r less itself {s} ({100 * s / r:.2f}%)")
LONG, broken = [], []
for o in SYSTEMS:
    want = [(e, w) for e in ["bash"] + (["powershell", "pwsh"] if o.startswith("windows") else []) for w in ("no name", "token on each 20th line")]
    for s in SEEDS:
        l = [json.loads(q[q.index('{"part"'):]) for q in LOGS.get(f"e320-long ({o}, {s})", "").splitlines() if '{"part"' in q]
        if [(d["engine"], d["what"]) for d in l] != want or any(str(d["seed"]) != s or d["set"] != WORDS or d["pairs"] != 7 for d in l): broken.append(f"{o} {s}: {len(l)} lines of {len(want)}")
        LONG += [(f"{o} {s} {d['engine']}, {d['what']}", d) for d in l]
say(8, "a build log of 130 KB, v / r at most " + str(max((d["v / r"] for _, d in LONG), default=None)), [f"{w}: {d['v / r']} times as long, v said {d['said v']}, r {d['said r']}" for w, d in LONG if d["v / r"] > 1.5 or set(d["said v"]) - {"allowed"} - ({"late"} if "late" in d["said r"] else set())])
for w, d in LONG: print(f"   {w}: r {d['r, s']} s, v {d['v, s']} s, slowest {d['slowest v, s']}; r said {'/'.join(d['said r'])}, v {'/'.join(d['said v'])}")
print("condition 6, the 200 KB on a quiet Mac, and condition 7, the jobs of the checks: see the plan"); print("FAILED: " + ", ".join(map(str, failed)) if failed else "1 TO 5 AND 8 HOLD")
