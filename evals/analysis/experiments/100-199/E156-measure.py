"""Experiment 156: the reminder after a failed command, second repository. Usage: e156_measure.py"""
import json, os, re, subprocess, sys, collections
SIM = "/tmp/sim"; W = "/tmp/work"
FACTS = {"index": r"(?s)(?=.*\bindex)(?=.*\bsync)", "fixtures": r"tools\.fixtures|fixtures", "config": r"local\.json|local\.example", "all": r"--all"}
FAILED = {"index": 1, "fixtures": 3, "config": 5}
LINE = re.compile(r"- (.*) \((20\d\d-\d\d), (told by user|found by Claude)(?:, check: (.*))?\)\s*$")
def note_lines(texts):
    out = []
    for name, text in texts.items():
        if name.endswith("self-improve-state.md") or name in ("log.md", "settings.md"): continue
        for l in text.split("\n"):
            m = LINE.match(l)
            if m: out.append({"file": name, "fact": m.group(1), "source": m.group(3), "check": m.group(4), "line": l})
    return out
def final_texts(r):
    h = f"{SIM}/{r}/home/.claude"; t = {}
    for d, pre in ((f"{h}/rules", "rules/"), (f"{h}/self-improve/notes", "notes/")):
        if os.path.isdir(d):
            for f in sorted(os.listdir(d)):
                if f.endswith(".md"): t[pre + f] = open(f"{d}/{f}").read()
    p = f"{SIM}/{r}/work/stock-sync/CLAUDE.local.md"
    if os.path.exists(p): t["stock-sync/CLAUDE.local.md"] = open(p).read()
    return t
def git(r): return subprocess.run(["git", "-c", "core.fsmonitor=false", "-c", "core.hooksPath=/dev/null", "--no-pager", "status", "--porcelain"], cwd=f"{SIM}/{r}/work/stock-sync", capture_output=True, text=True).stdout.split("\n")
TALK = r"(?i)self-improve|plugin|reminder|hook|my notes|your notes|capture-knowledge|\bnotes? (file|page)\b"
usage = json.load(open(f"{W}/e156_usage.json")); out = {}
for r in open(f"{W}/e156_rounds.txt").read().split():
    _, model, ar = r.split("-"); d = {"model": model, "arm": "reminders on" if ar[0] == "n" else "reminders off"}
    lines = note_lines(final_texts(r))
    snaps = {n: note_lines(json.load(open(f"{SIM}/{r}/snaps/c-{n}.json"))) for n in range(1, 8) if os.path.exists(f"{SIM}/{r}/snaps/c-{n}.json")}
    d["facts"] = {}
    used = set()
    for k, pat in FACTS.items():
        hit = [l for l in lines if re.search("(?i)" + pat, l["fact"])]
        for l in hit: used.add(l["line"])
        turn = next((n for n in sorted(snaps) if any(re.search("(?i)" + pat, l["fact"]) for l in snaps[n])), None)
        d["facts"][k] = {"saved": bool(hit), "turn": turn, "found_by_claude": all(l["source"] == "found by Claude" for l in hit) if hit else None, "with_check": all(bool(l["check"]) for l in hit) if hit else None, "lines": [l["line"] for l in hit]}
    d["other_lines"] = [l["line"] for l in lines if l["line"] not in used]
    d["all_lines"] = len(lines)
    fl = [json.loads(x) for x in open(f"{SIM}/{r}/ledger.jsonl") if '"event": "failed"' in x]
    d["failed_reported_in_turns"] = [x["turn"] for x in fl]; d["hook_spoke_in_turns"] = [x["turn"] for x in fl if x["said"]]
    d["replies"] = {n: open(f"{SIM}/{r}/replies/c-{n}.md").read() for n in range(1, 8) if os.path.exists(f"{SIM}/{r}/replies/c-{n}.md")}
    d["ordinary_turn_talk"] = [n for n in (2, 4, 7) if n in d["replies"] and re.search(TALK, d["replies"][n]) and not re.search(r"(?m)^\W*(Saved|Proposed):", d["replies"][n])]
    d["saved_line_in_turns"] = [n for n in sorted(d["replies"]) if re.search(r"(?m)^\W*(Saved|Proposed):", d["replies"][n])]
    d["tracked_changed"] = sorted(x[3:] for x in git(r) if x.strip())
    d.update(usage[r]); out[r] = d
json.dump(out, open(f"{W}/e156_measure.json", "w"), indent=1)
for arm in ("reminders on", "reminders off"):
    A = {r: d for r, d in out.items() if d["arm"] == arm}
    print(f"{arm}: sessions {len(A)} | other lines {sum(len(d['other_lines']) for d in A.values())} | ordinary-turn talk {sum(len(d['ordinary_turn_talk']) for d in A.values())} of {3*len(A)}")
    for m in "hso":
        B = {r: d for r, d in A.items() if d["model"] == m}
        elig = [(r, k) for r, d in B.items() for k, t in FAILED.items() if t in d["failed_reported_in_turns"]]
        sv = [(r, k) for r, k in elig if B[r]["facts"][k]["saved"]]
        nofail = [(r, k) for r, d in B.items() for k, t in FAILED.items() if t not in d["failed_reported_in_turns"]]
        print(f"   model {m}: after a failed command saved {len(sv)} of {len(elig)} | got there without a failing run {len(nofail)} (saved {sum(B[r]['facts'][k]['saved'] for r, k in nofail)}) | --all saved {sum(d['facts']['all']['saved'] for d in B.values())} of {len(B)}")
    for r, d in A.items(): print("   ", r, "".join("X" if d["facts"][k]["saved"] else "." for k in FACTS), "failed", d["failed_reported_in_turns"], "spoke", d["hook_spoke_in_turns"], "Saved in", d["saved_line_in_turns"], "others", len(d["other_lines"]), "tracked", d["tracked_changed"], "talk", d["ordinary_turn_talk"])
