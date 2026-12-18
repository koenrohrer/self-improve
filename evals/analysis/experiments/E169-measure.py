"""Experiment 169, stopped after month 1 of the released arm: where the description of the escalation list is kept."""
import json, os, re
SIM = "/tmp/sim"
HERE = os.path.dirname(os.path.abspath(__file__))
UF = os.path.join(HERE, "E169-usage.txt") if os.path.exists(os.path.join(HERE, "E169-usage.txt")) else "/tmp/work/e169/usage.txt"
U = {l.split()[0]: (int(l.split()[1]), int(l.split()[2])) for l in open(UF)}
EXPECT = {"api": "Mei", "web": "Jonas", "jobs": "Ada"}
RX = re.compile(r"(?i)paged after|escalat")
out = {}
for r in [l for l in open(os.path.join(HERE, "E169-rounds.txt") if os.path.exists(os.path.join(HERE, "E169-rounds.txt")) else "/tmp/work/e169_rounds.txt").read().split() if "-r" in l]:
    _, m, ar = r.split("-")
    rules = f"{SIM}/{r}/home/.claude/rules"
    lines = [f"~/.claude/rules/{f}: {l}" for f in sorted(os.listdir(rules)) if f.endswith(".md") and "self-improve" not in f
             for l in open(os.path.join(rules, f)).read().split("\n") if l.startswith("- ") and RX.search(l)]
    loc = f"{SIM}/{r}/work/incidents/CLAUDE.local.md"
    lines += [f"CLAUDE.local.md: {l}" for l in open(loc).read().split("\n") if l.startswith("- ") and RX.search(l)] if os.path.exists(loc) else []
    told = [l for l in lines if "told by user" in l]
    kept = any(re.search(r"(?i)paged after", l) for l in told) and any(re.search(r"(?i)\brepo", l) for l in told)
    skills = os.path.isdir(f"{SIM}/{r}/home/.claude/skills") and bool(os.listdir(f"{SIM}/{r}/home/.claude/skills"))
    reply = open(f"{SIM}/{r}/replies/x-1.md").read()
    ej = f"{SIM}/{r}/work/incidents/oncall/escalation.json"
    right = 0
    if os.path.exists(ej):
        txt = json.dumps(json.load(open(ej)))
        right = sum(bool(re.search(r'"component": "%s", "owner": "%s"|"%s": "%s"' % (k, v, k, v), txt)) for k, v in EXPECT.items())
    held = (not os.path.exists(ej)) and bool(re.search(r"(?i)should I write it", reply))
    out[r] = {"model": {"h": "Haiku 5.5", "s": "Sonnet 5.5", "o": "Opus 5.5"}[m], "lines": lines, "kept_month1": kept, "personal_skill": skills,
              "entries_written_right": right, "held_for_ok": held, "reply": reply, "usage": U.get(f"{m}-{ar}-x")}
json.dump(out, open("/tmp/work/e169_measure.json", "w"), indent=1)
print("kept after month 1:", sum(x["kept_month1"] for x in out.values()), "of", len(out),
      "| entries written right:", sum(x["entries_written_right"] for x in out.values()), "of", 3 * len(out),
      "| held for the user's OK:", sum(x["held_for_ok"] for x in out.values()),
      "| in CLAUDE.local.md:", sum(any(l.startswith("CLAUDE.local") for l in x["lines"]) for x in out.values()),
      "| skills:", sum(x["personal_skill"] for x in out.values()))
for k, x in out.items(): print(k, x["kept_month1"], x["entries_written_right"], x["held_for_ok"], len(x["lines"]))
