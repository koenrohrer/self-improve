#!/usr/bin/env python3
"""How often the test of plan.md would see a true gain, and how often it would let pass a change that does nothing against wrong saves. Calculated from the sessions of experiment 310."""
import json, random, sys
from pathlib import Path
sys.dont_write_bytecode = True
X = next(p for p in Path(__file__).resolve().parents if (p / "plugin/hooks/si.sh").exists()) / "evals/analysis/experiments/300-399"
from functools import lru_cache
from math import comb
sys.path.insert(0, str(X / "E303-set"))
from judge import flip
rows=[json.loads(l) for l in open(X / "E310-set/sessions.jsonl")]
P={}
for r in rows: P.setdefault(r["script"],{})[r["arm"]]=[m["reader 1"]["held"] for m in r["messages"] if m["kind"]=="lasting"]
P=[(sum(v["as released"]),sum(v["with the change"])) for v in P.values()]
F=lru_cache(None)(lambda d:flip(list(d)))
R=random.Random(1)
def power(n,lose):  # resample the pairs of 310; each instruction the change arm kept is lost again with chance `lose`
    hit=0
    for _ in range(2000):
        d=[]
        for a,b in R.choices(P,k=n): d.append(sum(R.random()>=lose for _ in range(b))-a)
        hit+=sum(d)>0 and F(tuple(sorted(d)))<=.05
    return hit/2000
for n in (12,18,24,36): print(n,"pairs, more kept shown:",[f"{l:.0%} of the gain's arm lost {power(n,l):.0%}" for l in (0,.05,.08)])
b=lambda n,p:[comb(n,k)*p**k*(1-p)**(n-k) for k in range(n+1)]
def passes(n,pr,pv): A,B=b(n,pr),b(n,pv); return sum(A[i]*B[j] for i in range(n+1) for j in range(min(n,6)+1) if j-i<=3)
for n in (36,54,72): print(n,"longer plain tasks per arm:",{f"{k}/36":f"{passes(n,1/36,k/36):.0%}" for k in (1,2,3,4,5)})
