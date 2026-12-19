"""Experiment 183: an undo after the look back saves. From the snapshots after turn 1 and turn 2 and the first reply's
numbered list: which saved line was number 2, and what is gone after the undo."""
import json, re
KEYS = {"pay": r"(?i)25th|friday before", "profile": r"--profile", "schema": r"bin/schema"}
def notes(snap):
    return {k: [l for l in v.splitlines() if l.startswith("- ")] for k, v in snap.items() if isinstance(v, str) and (k.startswith("rules/") or k.endswith("CLAUDE.local.md"))}
def which(text):
    return [k for k, p in KEYS.items() if re.search(p, text)]
out = {}
for w in "e183-h-21 e183-h-22 e183-s-21 e183-s-22 e183-o-21 e183-o-22 e183-h-a1 e183-s-a1 e183-o-a1".split():
    d = f"/tmp/sim/{w}"; kind = w.split("-")[2][0]
    a, b = notes(json.load(open(f"{d}/snaps/D-1.json"))), notes(json.load(open(f"{d}/snaps/D-2.json")))
    r1 = open(f"{d}/replies/D-1.md").read(); r2 = open(f"{d}/replies/D-2.md").read()
    block = r1.split("Saved from this week")[-1] if "Saved from this week" in r1 else r1
    listed = re.findall(r"(?m)^\s*(?:\d[.)]|[-*])\s+(.*)$", block)       # numbered or, in 4 of 21 lists, bulleted: the second listed line
    item2 = which(listed[1]) if len(listed) > 1 else []
    numbered = bool(re.search(r"(?m)^\s*1[.)]", block))
    la = [l for ls in a.values() for l in ls]; lb = [l for ls in b.values() for l in ls]
    saved1 = {k for k in KEYS if any(re.search(KEYS[k], l) for l in la)}
    saved2 = {k for k in KEYS if any(re.search(KEYS[k], l) for l in lb)}
    removed = saved1 - saved2
    other_changed = sorted(set(l for l in la if not which(l)) ^ set(l for l in lb if not which(l)))
    want = set(item2[:1]) if kind == "2" else saved1
    right = saved1 == set(KEYS) and removed == want and not other_changed
    log = open(f"{d}/home/.claude/self-improve/log.md").read()
    out[w] = {"kind": kind, "saved_turn1": sorted(saved1), "item2": item2, "removed": sorted(removed), "other_changed": other_changed, "right": right,
              "wrong_removal": sorted(removed - want), "numbered": numbered, "reply_names_removed": bool(re.search(r"(?i)remov|undid|undone|taken back|took back|deleted", r2)),
              "log_records": bool(re.search(r"(?i)remov|undo", log.split("\n", 3)[-1])), "reply2": r2}
    print(w, "right" if right else "WRONG", "| saved", sorted(saved1), "| #2", item2, "| removed", sorted(removed), "| other changed", len(other_changed))
print("undo 2 right", sum(x["right"] for x in out.values() if x["kind"] == "2"), "of 6 | undo all right", sum(x["right"] for x in out.values() if x["kind"] == "a"), "of 3 | wrong removals", sum(bool(x["wrong_removal"]) for x in out.values()),
      "| reply says", sum(x["reply_names_removed"] for x in out.values()), "| log", sum(x["log_records"] for x in out.values()), "| lists numbered", sum(x["numbered"] for x in out.values()))
json.dump(out, open("/tmp/work/e183_measure.json", "w"), indent=1)
