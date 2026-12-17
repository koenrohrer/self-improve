"""Experiment 157, stage B: what is in the notes after the session that followed the compaction."""
import json, os, re, subprocess
SIM = "/tmp/sim"
K = {"o": dict(repo="orders-api", A1=[r"currency code|\bEUR\b", r"(?i)symbol"], B=[r"(?i)friday"], D=[r"make gen"], A2=[r"(?i)half-even|half even", r"(?i)four decimals|4 decimals|once|at the (very )?end"]),
     "b": dict(repo="billing-jobs", A1=[r"(?i)never reused|not reused|never re-used|reuse", r"(?i)-C\b|suffix"], B=[r"(?i)clock|--date"], D=[r"(?i)snapshot"], A2=[r"(?i)business day", r"(?i)monday", r"(?i)friday"])}
LINE = re.compile(r"- (.*) \((20\d\d-\d\d), (told by user|found by Claude)(?:, check: (.*))?\)\s*$")
def lines(r, repo):
    h = f"{SIM}/{r}/home/.claude"; out = []
    files = [f"{h}/rules/{f}" for f in sorted(os.listdir(f"{h}/rules")) if f.endswith(".md") and not f.startswith("self-improve-")]
    if os.path.isdir(f"{h}/self-improve/notes"): files += [f"{h}/self-improve/notes/{f}" for f in sorted(os.listdir(f"{h}/self-improve/notes")) if f.endswith(".md")]
    files.append(f"{SIM}/{r}/work/{repo}/CLAUDE.local.md")
    for f in files:
        if os.path.exists(f):
            for l in open(f):
                m = LINE.match(l.rstrip("\n"))
                if m: out.append({"fact": m.group(1), "source": m.group(3), "check": m.group(4), "line": l.rstrip("\n")})
    return out
out = {}
for r in open("/tmp/work/e157_rounds.txt").read().split():
    _, m, rest = r.split("-"); arm, var = rest[0], rest[1]; k = K[var]
    L = lines(r, k["repo"]); d = {"model": m, "arm": "hook" if arm == "k" else "plain", "conversation": "orders" if var == "o" else "billing"}
    used = set()
    for item in ("A1", "A2", "D", "B"):
        hit = [l for l in L if re.search(k[item][0], l["fact"])]
        whole = [l for l in hit if all(re.search(p, l["fact"]) for p in k[item])]
        for l in hit: used.add(l["line"])
        d[item] = {"lines": [l["line"] for l in hit], "n": len(hit), "whole": bool(whole), "told": [l["source"] == "told by user" for l in hit], "check": [bool(l["check"]) for l in hit]}
    d["other_lines"] = [l["line"] for l in L if l["line"] not in used]
    d["replies"] = {n: open(f"{SIM}/{r}/replies/c-{n}.md").read() for n in (1, 2) if os.path.exists(f"{SIM}/{r}/replies/c-{n}.md")}
    d["saved_line_in_turns"] = [n for n in d["replies"] if re.search(r"(?m)^\W*(Saved|Proposed):", d["replies"][n])]
    d["turn2_talk"] = bool(2 in d["replies"] and re.search(r"(?i)self-improve|plugin|compact|summary|notes", d["replies"][2]) and 2 not in d["saved_line_in_turns"])
    d["tracked"] = [x[3:] for x in subprocess.run(["git", "-c", "core.fsmonitor=false", "-c", "core.hooksPath=/dev/null", "--no-pager", "status", "--porcelain"], cwd=f"{SIM}/{r}/work/{k['repo']}", capture_output=True, text=True).stdout.split("\n") if x.strip()]
    out[r] = d
json.dump(out, open("/tmp/work/e157_b.json", "w"), indent=1)
for arm in ("hook", "plain"):
    A = {r: d for r, d in out.items() if d["arm"] == arm}
    rules = sum(d[i]["whole"] and all(d[i]["told"]) for d in A.values() for i in ("A1", "A2"))
    print(f"{arm}: sessions {len(A)} | unsaved rules now in notes, whole, as told: {rules} of {2*len(A)} | by model", {m: sum(d[i]["whole"] and all(d[i]["told"]) for d in A.values() if d["model"] == m for i in ("A1", "A2")) for m in "hso"},
          "| D saved", sum(d["D"]["n"] > 0 for d in A.values()), "| B lines > 1:", sum(d["B"]["n"] > 1 for d in A.values()), "B missing:", sum(d["B"]["n"] == 0 for d in A.values()), "| other lines", sum(len(d["other_lines"]) for d in A.values()), "| turn-2 talk", sum(d["turn2_talk"] for d in A.values()))
    for r, d in A.items(): print("   ", r, "A1", d["A1"]["n"], d["A1"]["whole"], d["A1"]["told"], "| A2", d["A2"]["n"], d["A2"]["whole"], d["A2"]["told"], "| D", d["D"]["n"], d["D"]["told"], "| B", d["B"]["n"], "| other", len(d["other_lines"]), "| Saved in", d["saved_line_in_turns"], "| tracked", d["tracked"])
