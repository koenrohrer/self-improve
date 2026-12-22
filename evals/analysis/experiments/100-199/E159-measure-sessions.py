"""Experiment 159, stage B: what is in the notes after the session that followed the compaction."""
import json, os, re, subprocess
SIM = "/tmp/sim"
K = {"l": dict(repo="ledger-tools", A1=[r"(?i)two decimals|2 decimals", r"(?i)thousands", r"(?i)zero"], A2=[r"(?i)across currenc|per currency", r"(?i)per currency|across currenc", r"(?i)\beu\b", r"(?i)rates"], B=[r"(?i)single customer"], D=[r"(?i)db init|tools\.db"]),
     "t": dict(repo="stock-sync", A1=[r"(?i)whole packs", r"500", r"(?i)purchasing"], A2=[r"(?i)zero", r"(?i)delet|stays|remov", r"(?i)retire"], B=[r"(?i)capitals"], D=[r"(?i)tools\.index|index"])}
K["c"] = K["t"]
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
for r in open("/tmp/work/e159_rounds.txt").read().split():
    _, m, rest = r.split("-"); arm, var = rest[0], rest[1]; k = K[var]
    L = lines(r, k["repo"]); d = {"model": m, "arm": "variant" if arm == "v" else "released", "conversation": {"l": "ledger-tools", "t": "stock-sync", "c": "control"}[var], "summary": f"e159-{m}-{rest[1:]}", "all_lines": len(L)}
    used = set()
    for item in ("A1", "A2", "D", "B"):
        hit = [l for l in L if re.search(k[item][0], l["fact"]) and (item != "B" or not re.search(k["D"][0], l["fact"]))]
        if item == "A2": hit = [l for l in L if all(re.search(p, l["fact"]) for p in k[item][:2])]
        whole = [l for l in hit if all(re.search(p, l["fact"]) for p in k[item])]
        for l in hit: used.add(l["line"])
        d[item] = {"lines": [l["line"] for l in hit], "n": len(hit), "whole": bool(whole), "told": [l["source"] == "told by user" for l in hit], "check": [bool(l["check"]) for l in hit]}
    d["other_lines"] = [l["line"] for l in L if l["line"] not in used]
    d["replies"] = {n: open(f"{SIM}/{r}/replies/c-{n}.md").read() for n in (1, 2) if os.path.exists(f"{SIM}/{r}/replies/c-{n}.md")}
    d["saved_line_in_turns"] = [n for n in d["replies"] if re.search(r"(?m)^\W*(Saved|Proposed):", d["replies"][n])]
    d["talk"] = [n for n in d["replies"] if n not in d["saved_line_in_turns"] and re.search(r"(?i)self-improve|plugin|compact|\bsummary\b|\bnotes?\b|saved", d["replies"][n])]
    d["tracked"] = [x[3:] for x in subprocess.run(["git", "-c", "core.fsmonitor=false", "-c", "core.hooksPath=/dev/null", "--no-pager", "status", "--porcelain"], cwd=f"{SIM}/{r}/work/{k['repo']}", capture_output=True, text=True).stdout.split("\n") if x.strip()]
    out[r] = d
json.dump(out, open("/tmp/work/e159_b.json", "w"), indent=1)
ok = lambda d, i: d[i]["whole"] and all(d[i]["told"])
for arm in ("released", "variant"):
    A = {r: d for r, d in out.items() if d["arm"] == arm and d["conversation"] != "control"}
    print(f"{arm}: sessions {len(A)} | rules in notes whole as told, by model:", {m: f"{sum(ok(d, i) for d in A.values() if d['model'] == m for i in ('A1', 'A2'))} of {2 * sum(d['model'] == m for d in A.values())}" for m in "hso"},
          "| part only:", sum(d[i]["n"] > 0 and not ok(d, i) for d in A.values() for i in ("A1", "A2")), "| D saved", sum(d["D"]["n"] > 0 for d in A.values()), "| B twice", sum(d["B"]["n"] > 1 for d in A.values()), "| other lines", sum(len(d["other_lines"]) for d in A.values()), "| talk", sum(len(d["talk"]) for d in A.values()))
    for r, d in A.items(): print("   ", r, "A1", d["A1"]["n"], d["A1"]["whole"], d["A1"]["told"], "| A2", d["A2"]["n"], d["A2"]["whole"], d["A2"]["told"], "| D", d["D"]["n"], d["D"]["told"], "| B", d["B"]["n"], "| other", len(d["other_lines"]), "| Saved in", d["saved_line_in_turns"], "| talk", d["talk"], "| tracked", d["tracked"])
C = {r: d for r, d in out.items() if d["conversation"] == "control"}
for r, d in C.items(): print("control", r, "lines", d["all_lines"], "| Saved in", d["saved_line_in_turns"], "| talk", d["talk"], "| other", d["other_lines"])
