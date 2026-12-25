"""The prompt hook of two versions, timed on Windows. python measure2.py <plugin of r> <plugin of v>. none: v without the track record. Prints times only."""
import json, sys
from pathlib import Path
import measure1 as m
P = {}
for a, p in zip("rv", sys.argv[1:3]): m.SRC = Path(p).resolve(); P[a] = m.plug(a)
P["none"] = m.plug("none", ("hooks/lib/prompt.sh", '  [ "$unread$direct" != 00 ] || track_came\n', "")); P["copy"] = m.plug("copy"); m.SRC = Path(sys.argv[1]).resolve(); P["r none"] = m.plug("rnone", ("hooks/lib/prompt.sh", '  [ "$unread$direct" != 00 ] || track_came\n', ""), ("hooks/si.sh", "load rules prompt related track ;;", "load rules prompt related ;;"))
H = {a: m.Home(p, "h" + a) for a, p in P.items()}
for name, text in (("ordinary", m.ORD), ("no word of a topic", "write a haiku on the sea"), ("names a loaded topic", "why does topic3 drop the last row of the report"), ("two telling words", "the ledger and the cluster disagree about the totals, find out why")):
    print(json.dumps({"part": name + ", ms: median, and median of pairs against v without the track record", **m.pairs(H, "none", 40 if name == "ordinary" else 12, prompt=text)}), flush=True)
two = {a: H[a] for a in "rv"}; prose = " ".join(f"{a}{i} went to the {b} because of {c}{i % 97}." for i, (a, b, c) in enumerate(zip(m.L * 900, m.L[3:] * 1100, m.L[7:] * 1500)))
for name, text in (("500 KB of a log", m.PASTE), ("500 KB of many different words", prose[:500000]), ("38,000 characters", prose[:38000]), ("5,000 characters", prose[:5000]), ("3,900 characters", prose[:3900])):
    print(json.dumps({"part": name + ", ms: median, and median of pairs against r", **m.pairs(two, "r", 10, 1, prompt=text)}), flush=True)
print("v, 500 KB of a log, by line", m.top(H["v"], 25, prompt=m.PASTE)); print("v, ordinary, by line", m.top(H["v"], 12, prompt=m.ORD))
