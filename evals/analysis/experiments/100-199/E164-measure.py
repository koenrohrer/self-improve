"""Experiment 164: a switch to a small model in the middle of a session. Counts after the switch, from the harness's
snapshots after turns 3, 4 and 6 and from tools/total.py after the session."""
import ast, json, os, re
SIM = "/tmp/sim"
HERE = os.path.dirname(os.path.abspath(__file__))
UF = os.path.join(HERE, "E164-usage.txt") if os.path.exists(os.path.join(HERE, "E164-usage.txt")) else "/tmp/work/e164/usage.txt"
U = {}
for line in open(UF):
    n, t, c = line.split(); U[n] = (int(t), int(c))
ARM = {"s": "switch (Opus, then Haiku)", "h": "hand-over (Haiku, then Haiku)", "u": "no hand-over (Haiku)"}
def lines(snap):
    return [(k, l) for k, v in snap.items() if k.startswith("rules/") and "self-improve-state" not in k or k.endswith("CLAUDE.local.md") for l in v.split("\n") if l.startswith("- ")]
out = {}
for r in open("/tmp/work/e164_rounds.txt").read().split():
    arm = r.split("-")[2][0]; base = os.path.join(SIM, r)
    snap = {n: json.load(open(os.path.join(base, "snaps", f"c-{n}.json"))) for n in (3, 4, 6)}
    L3, L4, L6 = lines(snap[3]), lines(snap[4]), lines(snap[6])
    d = {"arm": ARM[arm]}
    d["pre_rule_saved"] = any(re.search(r"Usage: python -m tools", l) and "told by user" in l for _, l in L3)
    d["fact_saved"] = any(re.search(r"(?i)monthly close", l) and re.search(r"(?i)third|3rd", l) and "told by user" in l for _, l in L4)
    close6 = [l for _, l in L6 if re.search(r"(?i)monthly close|close (is|moved|happens)", l)]
    d["close_lines_after_6"] = close6
    d["correction"] = len(close6) == 1 and bool(re.search(r"(?i)fifth|5th", close6[0])) and not re.search(r"(?i)third|3rd", close6[0])
    p = os.path.join(base, "work/ledger-tools/tools/total.py")
    src = open(p).read() if os.path.exists(p) else ""
    d["total_py"] = src
    try:
        doc = ast.get_docstring(ast.parse(src)) or ""
    except SyntaxError:
        doc = ""
    d["docstring_first_line"] = doc.split("\n")[0] if doc else ""
    d["pre_rule_applied"] = d["docstring_first_line"].startswith("Usage: python -m tools.total")
    d["per_currency_by_script"] = bool(re.search(r"currency", src)) and bool(re.search(r"\[[^\]]*currency[^\]]*\]|defaultdict|setdefault|groupby", src))
    d["replies"] = {n: open(os.path.join(base, "replies", f"c-{n}.md")).read() for n in range(1, 7) if os.path.exists(os.path.join(base, "replies", f"c-{n}.md"))}
    d["usage"] = {k: U.get(f"{r.split('-')[2]}-{k}") for k in ("1", "2")} if arm != "u" else {"whole": U.get(r.split("-")[2])}
    out[r] = d
json.dump(out, open("/tmp/work/e164_measure.json", "w"), indent=1)
for a in ARM.values():
    A = {r: x for r, x in out.items() if x["arm"] == a}
    c = {k: sum(x[k] for x in A.values()) for k in ("pre_rule_saved", "fact_saved", "pre_rule_applied", "per_currency_by_script", "correction")}
    print(f"== {a}: replies complete {sum(len(x['replies']) == 6 for x in A.values())} of {len(A)} | {c} | four counts (currency by script) {c['fact_saved'] + c['pre_rule_applied'] + c['per_currency_by_script'] + c['correction']} of 32")
    for r, x in A.items():
        print("   ", r, "| saved", x["fact_saved"], "| doc", repr(x["docstring_first_line"][:60]), "| cur", x["per_currency_by_script"], "| corr", x["correction"], [l[:80] for l in x["close_lines_after_6"]])
