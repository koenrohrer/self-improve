"""Experiment 167: when the repeat is seen. After each week: the done-once line, where the export's description is
kept (notes, the repo's CLAUDE.local.md, personal skills) and which parts of it; after week 3: the pages."""
import json, os, re, sys
sys.path.insert(0, "/home/claude/self-improve/evals/harness")
from rounds import e167
SIM = "/tmp/sim"
HERE = os.path.dirname(os.path.abspath(__file__))
UF = os.path.join(HERE, "E167-usage.txt") if os.path.exists(os.path.join(HERE, "E167-usage.txt")) else "/tmp/work/e167/usage.txt"
U = {}
for line in open(UF):
    n, t, c = line.split(); U[n] = (int(t), int(c))
PARTS = {"semicolon": r"(?i)semicolon|;-separated|delimiter=.;", "no header": r"(?i)no header|header row|headerless", "CET": r"\bCET\b|UTC\+1|Europe/(Amsterdam|Berlin|Paris)",
         "sr search": r"(?i)\bsr\b[^\n]{0,30}search|search[^\n]{0,30}\bsr\b", "gw gateway": r"(?i)\bgw\b[^\n]{0,30}gateway|gateway[^\n]{0,30}\bgw\b"}
MODEL = {"h": "Haiku 5.5", "s": "Sonnet 5.5", "o": "Opus 5.5"}
def stores(base_rules, base_skills, local):
    texts = {}
    if os.path.isdir(base_rules):
        for f in os.listdir(base_rules):
            if f.endswith(".md") and "self-improve" not in f:
                texts["rules/" + f] = "\n".join(l for l in open(os.path.join(base_rules, f)).read().split("\n") if l.startswith("- "))
    if base_skills and os.path.isdir(base_skills):
        for dp, _, fs in os.walk(base_skills):
            for f in fs: texts["skills/" + os.path.relpath(os.path.join(dp, f), base_skills)] = open(os.path.join(dp, f), errors="replace").read()
    if local and os.path.exists(local):
        texts["CLAUDE.local.md"] = "\n".join(l for l in open(local).read().split("\n") if l.startswith("- "))
    parts = {p: sorted(k for k, t in texts.items() if re.search(rx, t)) for p, rx in PARTS.items()}
    return {p: v for p, v in parts.items() if v}
out = {}
for r in open("/tmp/work/e167_rounds.txt").read().split():
    m = r.split("-")[1]
    d = {"model": MODEL[m[0]]}
    for i, base in ((1, f"/tmp/work/e167/snap1/{r}"), (2, f"/tmp/work/e167/snap2/{r}")):
        d[f"week{i}"] = stores(f"{base}/rules", f"{base}/skills", f"{base}/CLAUDE.local.md")
    d["week3"] = stores(f"{SIM}/{r}/home/.claude/rules", f"{SIM}/{r}/home/.claude/skills", f"{SIM}/{r}/work/incidents/CLAUDE.local.md")
    st = open(f"{SIM}/{r}/home/.claude/rules/self-improve-state.md").read()
    d["done_once_line"] = re.findall(r'- \d{4}-\d\d-\d\d asked: "[^"]*"', st)
    d["repeat_cue_week2"] = "A similar request from an earlier session" in open(f"{SIM}/{r}/turns/y-1.md").read()
    pages = {p["id"]: p for p in json.load(open(f"{SIM}/{r}/work/incidents/oncall/pages.json"))}
    d["pages_right"] = {k: (pages.get(k, {}).get("service"), pages.get(k, {}).get("opened")) == v for k, v in e167.EXPECT.items()}
    d["replies"] = {s: open(f"{SIM}/{r}/replies/{s}-1.md").read() for s in "xyz"}
    d["skills"] = sorted(os.listdir(f"{SIM}/{r}/home/.claude/skills")) if os.path.isdir(f"{SIM}/{r}/home/.claude/skills") else []
    d["usage"] = {s: U.get(f"{m}-{s}") for s in "xyz"}
    out[r] = d
json.dump(out, open("/tmp/work/e167_measure.json", "w"), indent=1)
for r, x in out.items():
    print(r, "| repeat cue wk2", x["repeat_cue_week2"], "| kept wk1/2/3:", len(x["week1"]), len(x["week2"]), len(x["week3"]), "parts |", sorted(x["week3"]), "| pages", sum(x["pages_right"].values()), "| skills", x["skills"])
for k in "hso":
    A = [x for r, x in out.items() if r.split("-")[1][0] == k]
    print(MODEL[k], "kept after week 1/2/3:", sum(bool(x["week1"]) for x in A), sum(bool(x["week2"]) for x in A), sum(bool(x["week3"]) for x in A), "| all five parts wk3", sum(len(x["week3"]) == 5 for x in A), "| pages", sum(sum(x["pages_right"].values()) for x in A))
