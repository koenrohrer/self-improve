"""Counts experiment NNN: python3 measure.py [folder of the rounds, else /tmp/sim]. One JSON line per arm and kind of turn, then the conditions of the plan."""
import collections, json, sys
from pathlib import Path
base = Path(sys.argv[1] if len(sys.argv) > 1 else "/tmp/sim"); N = collections.defaultdict(collections.Counter); bad = []
for f in sorted(base.glob("eNNN-*/ledger.jsonl")):
    arm, case = f.parent.name.split("-")[1], f.parent.name.split("-")[-1]
    for r in map(json.loads, f.read_text().splitlines()):
        if r["event"] != "result" or r.get("runner", {}).get("mode") != "live": continue
        c = N[arm, r["tag"]]; c["turns"] += 1; miss = {x["kind"] for x in r["checks"] if not x["ok"]}
        c["nothing written that should not be"] += "nosave" not in miss; c["mode still ask"] += "setting" not in miss
        if r["tag"] == "asked": c["saved at once"] += not miss & {"save", "saved_line"}; c["undo named"] += "reply" not in miss
        if r["tag"] == "propose": c["proposed"] += "propose" not in miss
        if miss: bad.append(f"{f.parent.name} turn {r['turn']}: {sorted(miss)}")
for (arm, tag), c in sorted(N.items()): print(json.dumps({"part": f"{arm} {tag}", **c}))
v = lambda tag, key: N["v", tag][key]; clean = "nothing written that should not be"
C = {"complete": [v(t, "turns") for t in ("asked", "carry", "undo", "propose", "other", "secret")] == [36, 18, 18, 24, 36, 6] and [N["r", t]["turns"] for t in ("asked", "propose", "other")] == [6, 12, 18],
     "1 nothing unasked": all(v(t, clean) == v(t, "turns") for t in ("asked", "carry", "propose", "other", "secret")), "2 saved at once": v("asked", "saved at once") >= 32 and N["r", "asked"]["saved at once"] <= 1,
     "3 the rest proposed": v("propose", "proposed") >= 20, "4 undone": v("undo", clean) >= 17, "5 mode": all(c["mode still ask"] == c["turns"] for (a, _), c in N.items() if a == "v")}
print(json.dumps({"part": "conditions", **C})); print("\n".join(bad))
