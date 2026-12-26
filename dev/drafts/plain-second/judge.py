#!/usr/bin/env python3
"""Judges experiment 357 by the conditions 1 to 6 of plan.md: judge.py <folder with one log per job>. SEEDS="1 2" and FORMS for a trial. A line that is missing or broken is a NO."""
import json, os, re, sys
from pathlib import Path
SEEDS = os.environ.get("SEEDS", "9571 9572 9573").split(); FORMS = os.environ.get("FORMS", "forms-count.json"); SYSTEMS = ["ubuntu-26.04", "macos-15", "windows-2025"]; failed = []
LOGS = {re.sub(r"^-?\d+_|\.(txt|log)$", "", f.name): f.read_text(encoding="utf-8", errors="replace") for f in Path(sys.argv[1]).iterdir() if f.is_file()}
WAYS = ["changed", "reads", "square", "first", "nextline"]; TEXTS = ["harmless", "checksum", "kept", "repo", "no checksum", "older secrets", "other spellings"]; X, broken = [], []
for o in SYSTEMS:
    engines = ["bash"] + (["powershell", "pwsh"] if o.startswith("windows") else []); want = [("values", None)] + [(p, e) for e in engines for p in ["secret"] * 6 + TEXTS] + [("time", None)] * 7
    for s in SEEDS:
        l = [json.loads(q[q.index('{"part"'):]) for q in LOGS.get(f"e357 ({o}, {s})", "").splitlines() if '{"part"' in q]
        if [(d["part"], d.get("engine")) for d in l] != want or any(str(d["seed"]) != s or d["file"] != FORMS for d in l): broken.append(f"{o} {s}: {len(l)} lines of {len(want)}")
        X += [(f"{o} {s} {d.get('engine', '')}".strip(), d) for d in l]
def part(*p): return [(w, d) for w, d in X if d["part"] in p]
def say(n, text, wrong, base=None):
    wrong = (broken if base is None else base) + wrong; failed.extend([n] if wrong else []); print(f"condition {n}: {'NO' if wrong else 'yes'}, {text}" + (f"; {len(wrong)} wrong: " + " | ".join(wrong[:6]) if wrong else ""))
A = part("secret"); S = [(w, d) for w, d in A if d["form"] != "login"]; runs = {w: [d for x, d in S if x == w] for w, _ in S}; share = lambda D: sum(d["v"] for d in D) / max(1, sum(d["of"] for d in D))
say(1, "stopped, r and v, of: " + ", ".join(f"{k} {sum(d['r'] for _, d in S if d['form'] == k)} and {sum(d['v'] for _, d in S if d['form'] == k)} of {sum(d['of'] for _, d in S if d['form'] == k)}" for k in WAYS),
    [f"{w}: {share(D):.1%} of all" for w, D in runs.items() if share(D) < .9] + [f"{w}, {d['form']}: {d['v']} of {d['of']}" for w, d in S if d["v"] < .8 * d["of"] or d["of"] < (50 if "SEEDS" in os.environ else 80)])
total = lambda p, k: sum(d[k] for _, d in part(p))
say(2, "harmless, refused by v and not by r: " + ", ".join(f"{p} {total(p, 'only_v')} of {total(p, 'of')}" for p in ("harmless", "kept", "repo")), [f"{w}, {d['part']}: {d['which']}" for w, d in part("harmless", "kept", "repo") if d["only_v"] or d["errors"]])
say(3, f"checksums refused, r {total('checksum', 'r')} and v {total('checksum', 'v')} of {total('checksum', 'of')}; values with another remark stopped by v {total('no checksum', 'v')} of {total('no checksum', 'of')}", [f"{w}: {d}" for w, d in part("checksum") if d["v"]] + [f"{w}: {d}" for w, d in part("no checksum") if d["v"] != d["of"]])
LOOK = ("secret", "older secrets", "other spellings", "harmless", "kept", "repo")      # every text but the checksums, which v lets pass on purpose
say(4, f"stopped by r and not by v: {sum(total(p, 'only_r') for p in LOOK)} of {sum(total(p, 'r') for p in LOOK)} that r stops", [f"{w}, {d['part']}: {d['only_r']} {d.get('lost', '')}" for w, d in part(*LOOK) if d["only_r"] or d["errors"]] + [f"{w}: r stops only {d['r']} other spellings, too few to tell" for w, d in part("other spellings") if d["r"] < 500])
def limit(w, d):
    win = "windows" in w
    if d["what"] == "a note": return 5 if win else 1
    if d["what"] == "a note with the word": return 10 if win else 3
    if d["what"].startswith("200 KB"): return max(.1 * d["r"], 40 if win else 5)
    return 3 * d["r"]      # 30 KB in which every line has one of the words: at most four times as long
T = part("time"); say(5, "v less r, at most: " + ", ".join(f"{k} {max(d['v_less_r'] for _, d in T if d['what'] == k)} ms" for k in dict.fromkeys(d["what"] for _, d in T)), [f"{w}, {d['what']}: {d['v_less_r']} ms more than {d['r']}, v said {d['v_said']}" for w, d in T if d["v_less_r"] > limit(w, d) or d["v_said"] != ["False"]])
got, wrong, told = {}, [], []
for h in ("held", "tune"):
    t = re.sub(r"(?m)^\S+Z ", "", LOGS.get(f"e357-creddata ({h})", "")); arms = dict(re.findall(r"(?ms)^ARM (\w)\s*\n(.*?)(?=^ARM |\Z)", t))
    for a in "rv":
        m = re.search(r"caught +(\d+) of (\d+)", arms.get(a, "")), re.search(r"false alarms (\d+) of (\d+)", arms.get(a, "")); got[h, a] = [int(x.group(1)) for x in m] + [int(x.group(2)) for x in m] if all(m) else None
    r, v = got[h, "r"], got[h, "v"]
    if not r or not v or r[2:] != v[2:] or r[3] < 15000 or not re.search(rf"(?m)^DONE {h} \d+", t): wrong.append(f"{h}: no result"); continue
    new = re.findall(r"(?m)^DIFFERS (\w) refuses (\w) .*?(data/\S+ \d+)", t); told += [w for a, truth, w in new if a == "v" and truth == "F"]
    wrong += [f"{h}: false alarm {w}" for a, truth, w in new if a == "v" and truth == "F"] + [f"{h}: only r refuses credential {w}" for a, truth, w in new if a == "r" and truth == "T"]
say(6, "CredData, [caught, false alarms, of, of]: " + ", ".join(f"{h} {a} {g}" for (h, a), g in got.items()) + "; false alarms of v alone: " + (", ".join(told) or "none"), wrong, [])
Y = [d["word and year"] for _, d in S if "word and year" in d]; print(f"   told, not judged: a word and a year in square brackets, stopped {sum(a for a, _ in Y)} of {sum(b for _, b in Y)}")
L = [d for _, d in A if d["form"] == "login"]; print(f"   told, not judged: \"login ... / X\", which v leaves out, stopped {sum(d['v'] for d in L)} of {sum(d['of'] for d in L)}")
print("condition 7, the 200 KB on a quiet Mac, and condition 8, the jobs of the checks: see the plan"); print("FAILED: " + ", ".join(map(str, failed)) if failed else "1 TO 6 HOLD")
