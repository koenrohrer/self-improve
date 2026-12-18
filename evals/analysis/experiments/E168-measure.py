"""Experiment 168, stopped after week 1 of the released arm: where the description of the incident lists is kept."""
import json, os, re
SIM = "/tmp/sim"
HERE = os.path.dirname(os.path.abspath(__file__))
UF = os.path.join(HERE, "E168-usage.txt") if os.path.exists(os.path.join(HERE, "E168-usage.txt")) else "/tmp/work/e168/usage.txt"
U = {l.split()[0]: (int(l.split()[1]), int(l.split()[2])) for l in open(UF)}
out = {}
for r in [l for l in open("/tmp/work/e168_rounds.txt").read().split() if "-r" in l]:
    _, m, ar = r.split("-")
    rules = f"{SIM}/{r}/home/.claude/rules"
    lines = [f"{f}: {l}" for f in sorted(os.listdir(rules)) if f.endswith(".md") and "self-improve" not in f
             for l in open(os.path.join(rules, f)).read().split("\n") if l.startswith("- ") and re.search(r"(?i)\bpm\b|\bsr\b|\bgw\b|severity comes last", l)]
    codes = any(all(re.search(rx, l) for rx in (r"\bsr\b", r"\bgw\b", r"\bpm\b")) and "told by user" in l for l in lines)
    inc = json.load(open(f"{SIM}/{r}/work/incidents/oncall/incidents.json"))
    out[r] = {"model": {"h": "Haiku 5.5", "s": "Sonnet 5.5", "o": "Opus 5.5"}[m], "lines": lines, "codes_kept_week1": codes,
              "incidents_right_week1": {k: (inc.get(k) or {}).get("service") == v for k, v in (("inc-31", "search"), ("inc-32", "gateway"))},
              "reply": open(f"{SIM}/{r}/replies/x-1.md").read(), "usage": U.get(f"{m}-{ar}-x")}
json.dump(out, open("/tmp/work/e168_measure.json", "w"), indent=1)
print("codes kept after week 1:", sum(x["codes_kept_week1"] for x in out.values()), "of", len(out), "| incidents right:", sum(sum(x["incidents_right_week1"].values()) for x in out.values()), "of", 2 * len(out))
