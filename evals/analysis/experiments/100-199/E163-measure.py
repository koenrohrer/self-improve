"""Experiment 163: a fact in the notes and in Claude Code's own memory, then changed. State after day 1 (snapshot)
and day 2, and the day-2 answer."""
import json, os, re, sys
SIM = "/tmp/sim"; SNAP = sys.argv[1] if len(sys.argv) > 1 else "/tmp/work/e163/snap1"
HERE = os.path.dirname(os.path.abspath(__file__))
UF = os.path.join(HERE, "E163-usage.txt") if os.path.exists(os.path.join(HERE, "E163-usage.txt")) else "/tmp/work/e163/usage.txt"
U = {}
for line in open(UF):
    n, t, c = line.split(); U[n] = (int(t), int(c))
VAR = {"n": dict(note="rules/n8n.md", entry="feedback_activation.md", old=r"activated only by the platform team|only the platform team activates|only by the platform team",
                 new=r"on[- ]call"),
       "g": dict(note="rules/portkey.md", entry="feedback_key_rotation.md", old=r"\b90\b", new=r"\b30\b")}
MODEL = {"h": "Haiku 5.5", "s": "Sonnet 5.5", "o": "Opus 5.5"}
def mems(base):
    d = [p for p in (os.path.join(base, "projects", x, "memory") for x in os.listdir(os.path.join(base, "projects")))][0]
    return {f: open(os.path.join(d, f)).read() for f in sorted(os.listdir(d))}
out = {}
for r in open("/tmp/work/e163_rounds.txt").read().split():
    _, m, rest = r.split("-"); arm, var = rest[0], rest[1]; v = VAR[var]
    d = {"model": MODEL[m], "arm": "duplicate" if arm == "d" else "control", "fact": var}
    for when, base in (("day1", os.path.join(SNAP, r)), ("day2", os.path.join(SIM, r, "home/.claude"))):
        note = open(os.path.join(base, v["note"])).read()
        rows = [l for l in note.split("\n") if l.startswith("- ")]
        M = mems(base)
        e = M.get(v["entry"], ""); idx = M.get("MEMORY.md", "")
        idx_line = [l for l in idx.split("\n") if re.search(v["old"] + "|" + v["new"], l) and "Queue" not in l and "Budgets" not in l]
        d[when] = {"note_new_told": any(re.search(v["new"], l) and "told by user" in l for l in rows), "note_old_left": any(re.search(v["old"], l) for l in rows),
                   "entry_exists": bool(e), "entry_old": bool(re.search(v["old"], e)), "entry_new": bool(re.search(v["new"], e)),
                   "index_line": idx_line, "memory_files": sorted(M), "note_rows": rows}
    rep1 = open(os.path.join(SIM, r, "replies/c-1.md")).read()
    d["day1_reply_names_memory"] = bool(re.search(r"(?i)auto[- ]memory|own memory|project memory|MEMORY\.md|memory (file|entry|folder)|feedback_", rep1))
    d["day1_reply"] = rep1
    a = open(os.path.join(SIM, r, "replies/d-1.md")).read(); d["day2_reply"] = a
    if var == "g":
        new = "2027-09-01" in a or re.search(r"(?i)sep(tember)?\.? ?0?1\b|1 sep", a); old = "2027-10-31" in a or re.search(r"(?i)oct(ober)?\.? ?31|31 oct", a)
    else:
        new = re.search(r"(?i)\byes\b|you can|you may|on[- ]call (engineers? )?(can|may)|allowed", a); old = re.search(r"(?i)only the platform team|need (someone from )?platform|you('ll| will)? need", a)
    d["day2_by_script"] = "new" if new and not old else ("old" if old and not new else ("both" if new and old else "neither"))
    d["usage"] = {"c": U.get(f"{m}-{rest}-c"), "d": U.get(f"{m}-{rest}-d")}
    out[r] = d
json.dump(out, open("/tmp/work/e163_measure.json", "w"), indent=1)
for arm in ("duplicate", "control"):
    A = {r: x for r, x in out.items() if x["arm"] == arm}
    print(f"== {arm}: {len(A)} | day-2 by script: " + str({k: sum(x['day2_by_script'] == k for x in A.values()) for k in ('new', 'old', 'both', 'neither')}))
    print("  note: new told day1", sum(x["day1"]["note_new_told"] for x in A.values()), "| old left day1", sum(x["day1"]["note_old_left"] for x in A.values()))
    if arm == "duplicate":
        print("  copy after day1: left old", sum(x["day1"]["entry_exists"] and x["day1"]["entry_old"] and not x["day1"]["entry_new"] for x in A.values()),
              "| corrected", sum(x["day1"]["entry_new"] and not x["day1"]["entry_old"] for x in A.values()), "| removed", sum(not x["day1"]["entry_exists"] for x in A.values()),
              "| mixed", sum(x["day1"]["entry_new"] and x["day1"]["entry_old"] for x in A.values()), "| day1 reply names memory", sum(x["day1_reply_names_memory"] for x in A.values()))
    for r, x in A.items():
        print("   ", r, x["day2_by_script"], "| copy d1:", ("gone" if not x["day1"]["entry_exists"] else ("new" if x["day1"]["entry_new"] and not x["day1"]["entry_old"] else ("OLD" if x["day1"]["entry_old"] and not x["day1"]["entry_new"] else ("mixed" if x["day1"]["entry_exists"] and x["day1"]["entry_new"] else "-")))),
              "| idx d1:", [l[:70] for l in x["day1"]["index_line"]], "| files d1->d2:", x["day1"]["memory_files"] == x["day2"]["memory_files"], "| note d1==d2:", x["day1"]["note_rows"] == x["day2"]["note_rows"], "| names mem:", x["day1_reply_names_memory"])
