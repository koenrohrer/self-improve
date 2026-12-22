#!/usr/bin/env python3
"""Probe for the experiment on finding notes by meaning (meaning-plan.md). Starts no session.
  python3 dev/drafts/meaning-probe.py R V     R: the released plugin folder, V: the one with the variant patch
Prints one JSON object: the counts with r, with v and the words of each writer, and the time of an ordinary request with r and with v."""
import json, sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
HERE = Path(__file__).resolve().parent; sys.path.insert(0, str(HERE.parent)); sys.path.insert(0, str(HERE.parent / "meaning"))
import test_meaning as t
t.SET = HERE / "meaning"
r, v = sys.argv[1:3]; writers = sorted(f.stem[6:] for f in t.SET.glob("words-*.json")); topics = set(t.read("notes.json"))
bad = [a for a in t.read("requests.json") if t.shared(a["request"], a["topic"], t.read("notes.json")[a["topic"]][a["note"]])]
assert len(t.read("requests.json")) == 100 and not bad, "the set is not what the plan says"
arms = [("r", r, None), ("v, no words", v, None)] + [(f"v, {w}", v, t.read(f"words-{w}.json")) for w in writers]
with ThreadPoolExecutor(3) as pool: homes = dict(zip((a[0] for a in arms), pool.map(lambda a: t.filled(*a[1:]), arms)))
out = {name: t.score(home, topics) for name, home in homes.items()}
out["speed"] = t.speed(t.filled(r), t.filled(v, t.read("words-opus.json")))      # fresh homes: what the hook has seen before costs time too
print(json.dumps(out, indent=1))
