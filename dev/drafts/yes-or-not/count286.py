"""Experiment 286: every notes line that is new or gone after each message, by model."""
import json,re
from pathlib import Path
from collections import Counter,defaultdict
R=re.compile(r"^- (.*?)\s*\((20\d\d-\d\d), (told by user|found by Claude)(.*)\)\s*$")
B=Path('/tmp/r168/286'); M={'h':'haiku','s':'sonnet','o':'opus'}
def L(p):
    out={}
    for f,t in json.loads(p.read_text()).items():
        if not re.search(r'rules/|CLAUDE\.local|self-improve/notes',f) or 'self-improve-state' in f: continue
        for l in t.splitlines():
            if l.startswith('- '):
                m=R.match(l); out[(f,m[1] if m else l)]=(m[2],m[3],m[4]) if m else ('','','')
    return out
START=None
def starting(d):
    import re as r
    t=(d/'turns/w-1.md').read_text(); out={}
    for f,b in r.findall(r'(?ms)^Contents of \S*?/((?:rules|work)/\S+\.md).*?:\n\n(.*?)</system-reminder>',t):
        if 'self-improve-state' in f: continue
        for l in b.splitlines():
            if l.startswith('- '):
                m=R.match(l); out[(f,m[1] if m else l)]=(m[2],m[3],m[4]) if m else ('','','')
    return out
C=Counter(); new=[]; keys=Counter()
for d in sorted(B.glob('*/tlkep-*')):
    m=M[d.name.split('-')[1]]; C[m,'sessions']+=1; prev=None
    for k in json.loads((d/'snaps/w-1.json').read_text()): keys[k]+=1
    first=json.loads((d/'start.json').read_text()); 
    for n in (1,2,3):
        cur=L(d/f'snaps/w-{n}.json')
        if prev is None: prev=starting(d)
        T={t for _,t in prev}; add=[(f,t) for f,t in cur if t not in T]; gone=[(f,t) for f,t in prev if t not in {x for _,x in cur}]
        C[m,f'message {n}: lines new']+=len(add); C[m,f'message {n}: lines gone']+=len(gone); C[m,f'message {n}: sessions with a new line']+=bool(add)
        for f,t in add: new.append((d.name,m,n,f,t,cur[f,t][1],[g for _,g in gone]))
        prev=cur
json.dump(new,open('/tmp/r168/new286.json','w'),indent=0,ensure_ascii=False)
for k in sorted(C): print(k,C[k])
print(keys)
