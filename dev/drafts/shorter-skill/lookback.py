#!/usr/bin/env python3
"""lookback.py <events.jsonl> <worlds>     what the weekly look back adds to a conversation (third session, plugin arm)
A call belongs to it when it names the digest or look-back skill or `si.sh sessions`/`digest`.
Counted: the lines of the two skills that came back, what the command gave back (from the calls that ran nothing else), what
the calls wrote and their fixed cost. Other skills read in the same call are left out, and so are thinking and the reply."""
import json, re, sys
from collections import defaultdict
from pathlib import Path
sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "where-the-length-goes"))
import steps as E
import split as P
TOK = dict(haiku=(2.64, 169), sonnet=(2.73, 94), opus=(2.71, 96))
MINE = re.compile(r"skills/(digest|look-back)/|si\.sh\S* (sessions|digest)|cat \S*(digest|look-back)|for \w+ in [^;]*(digest|look-back)")
M = json.loads((Path(sys.argv[2]) / "map.json").read_text()); S = E.steps(map(json.loads, open(sys.argv[1], encoding="utf-8")))
kit = next(Path(sys.argv[2]).glob("*/plugins/S3/skills"))
same = lambda l: re.sub(r"/w\d+/", "/w/", re.sub(r"/work/[\w-]+", "/work/x", l))      # the worlds' own paths stand in the skills
OWN = {same(l) for k in ("digest", "look-back") for l in (kit / k / "SKILL.md").read_text().splitlines()}; OTHER = {same(l) for f in kit.glob("*/SKILL.md") for l in f.read_text().splitlines()} - OWN
tot = defaultdict(lambda: defaultdict(float)); n = defaultdict(int); seen = defaultdict(int); out = defaultdict(list)
for s in S.values():
    w, d = re.match(r"(w\d+)-(\d)", s["name"]).groups()
    if s["name"] == "w007-1" or M[w]["arm"] != "b" or d != "3": continue
    m = M[w]["model"]; n[m] += 1; hit = 0
    for x in s["steps"]:
        for c, g, t in x["back"]:
            j = json.dumps(g, ensure_ascii=False)
            if not MINE.search(j): continue
            hit = 1; L = [same(re.sub(r"^ *\d+\t", "", l)) for l in t.splitlines()]
            own = sum(P.size(l) + 1 for l in L if l in OWN); rest = sum(P.size(l) + 1 for l in L if l not in OWN and l not in OTHER)
            tot[m]["the two skills"] += own / TOK[m][0]
            if re.search(r"si\.sh\S* (sessions|digest)", j):
                alone = own < 10 and not re.search(r"git |ls |\bcat ", j); out[m] += [rest / TOK[m][0]] * alone
            tot[m]["calls"] += TOK[m][1] + P.size(g) / TOK[m][0]; tot[m]["number of calls"] += 1
            if "-v" in sys.argv: print(s["name"], round(own), round(rest), j[:330])
    seen[m] += hit
every = [x for m in TOK for x in out[m]]; each = sum(every) / len(every)      # the output by itself, from the calls that ran nothing else
print(f"output of the command, {len(every)} calls that ran nothing else: {each:.0f} tokens")
for m in TOK:
    v = {k: x / seen[m] for k, x in tot[m].items()}; calls = v.pop("number of calls")
    print(f"{m}: {seen[m]} of {n[m]} sessions, the two skills {v['the two skills']:.0f}, {calls:.1f} calls {v['calls']:.0f}, output {each:.0f}, together {sum(v.values()) + each:.0f}")
