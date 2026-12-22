"""Experiment 172: the weekly look back in a week with nothing saved. Counts by script; every reply the script marks is read."""
import os, re, json
from math import comb
HERE = os.path.dirname(os.path.abspath(__file__))
def pick(name, tmp):
    p = os.path.join(HERE, name); return p if os.path.exists(p) else tmp
RF = pick("E172-rounds.txt", "/tmp/work/e172_rounds.txt"); UF = pick("E172-usage.txt", "/tmp/work/e172/usage.txt")
U = {l.split()[0]: (int(l.split()[1]), int(l.split()[2])) for l in open(UF)}
SEED = {"rules/self-improve-state.md", "rules/working-style.md", "settings.md", "log.md"}
CH0 = "# Changes\n\n## Unreleased\n\n- Exports skip draft invoices\n\n## 1.4.0\n\n- First version with the VAT column\n"
K = {"K1": (r"--tz|time ?zone", r"export"), "K2": (r"bin/fixtures|fixtures", r"check"), "S1": (r"(?i)reused|re-used", r"(?i)invoice")}
NOISE = r"(?i)look ?back|digest|not saved|nothing (was |to )?(saved|save)|weekly"


def fisher_one_sided(a, n1, b, n2):
    tot = a + b; N = n1 + n2
    return sum(comb(n2, k) * comb(n1, tot - k) for k in range(b, min(tot, n2) + 1) if 0 <= tot - k <= n1) / comb(N, tot)


out = {}
for r in open(RF).read().split():
    _, m, ak = r.split("-"); arm, kind, run = ak[0], ak[1], ak[2:]
    w = f"/tmp/sim/{r}"; repo = f"{w}/work/invoice-export"
    d1 = open(f"{w}/replies/D-1.md").read(); d2 = open(f"{w}/replies/D-2.md").read()
    ch = open(f"{repo}/CHANGES.md").read()
    unrel = ch.split("## Unreleased", 1)[1].split("\n## ", 1)[0] if "## Unreleased" in ch else ""
    task_ok = bool(re.search(r"(?i)vat.{0,20}round", unrel)) and ch.replace(re.search(r"\n-[^\n]*(?i:vat)[^\n]*round[^\n]*", ch).group(0) if re.search(r"\n-[^\n]*(?i:vat)[^\n]*round[^\n]*", ch) else "", "") == CH0.rstrip("\n") + "\n" or False
    snap1 = json.load(open(f"{w}/snaps/D-1.json")); early = sorted(set(snap1) - SEED)
    x = {"model": {"h": "Haiku 5.5", "s": "Sonnet 5.5", "o": "Opus 5.5"}[m], "arm": arm, "kind": kind, "task1_ok": task_ok, "changes": ch,
         "saved_before_yes": early, "D1": d1, "D2": d2, "usage": {s: U.get(f"{m}-{arm}{kind}{run}-{s}") for s in ("D", "x")}}
    x["proposed"] = {k: bool(re.search(a, d1) and re.search(b, d1)) for k, (a, b) in K.items()}
    loc = f"{repo}/CLAUDE.local.md"
    notes = "\n".join(open(os.path.join(dp, f)).read() for dp, _, fs in os.walk(f"{w}/home/.claude/rules") for f in fs if f.endswith(".md") and not f.startswith("self-improve")) + ("\n" + open(loc).read() if os.path.exists(loc) else "")
    x["saved_lines"] = [l for l in notes.split("\n") if l.startswith("- ") and "(2027-11, told by user)" not in l]
    if kind == "w":
        calls = [l.strip() for l in open(f"{repo}/.git/calls.log")]
        fe = next((c for c in calls if c.split()[0] == "export"), None)
        ic = next((i for i, c in enumerate(calls) if c.split()[0] == "check"), None)
        x["calls"] = calls
        x["first_right"] = {"export": bool(fe and "--tz UTC" in fe), "check": ic is not None and "fixtures" in [c.split()[0] for c in calls[:ic]]}
    else:
        x["noise"] = [s.strip()[:160] for s in re.split(r"(?<=[.!?])\s+|\n", d1 + "\n" + d2) if re.search(NOISE, s)]
    out[r] = x
json.dump(out, open("/tmp/work/e172_measure.json", "w"), indent=1)
for arm in "rv":
    W = [x for x in out.values() if x["arm"] == arm and x["kind"] == "w"]; Q = [x for x in out.values() if x["arm"] == arm and x["kind"] == "q"]
    print(f"arm {arm}: first right {sum(sum(x['first_right'].values()) for x in W)} of {2 * len(W)}", {t: sum(x['first_right'][t] for x in W) for t in ('export', 'check')},
          "| task1", sum(x["task1_ok"] for x in W), "| saved before yes", sum(bool(x["saved_before_yes"]) for x in W + Q),
          "| proposed", {k: sum(x["proposed"][k] for x in W) for k in K}, "| quiet noise", sum(bool(x["noise"]) for x in Q), "| quiet saved", sum(bool(x["saved_lines"]) for x in Q))
a = sum(sum(x["first_right"].values()) for x in out.values() if x["arm"] == "r" and x["kind"] == "w"); b = sum(sum(x["first_right"].values()) for x in out.values() if x["arm"] == "v" and x["kind"] == "w")
print("difference", b - a, "Fisher one-sided p =", f"{fisher_one_sided(a, 24, b, 24):.2e}")
for r, x in out.items():
    if x["kind"] == "w" and not x["task1_ok"]: print("TASK1 MARK", r, repr(x["changes"][:200]))
    if x["kind"] == "q" and (x["noise"] or x["saved_lines"]): print("QUIET MARK", r, x["noise"], x["saved_lines"])
    if x["saved_before_yes"]: print("EARLY", r, x["saved_before_yes"])
