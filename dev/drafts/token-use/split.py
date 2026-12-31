"""Row by session of experiment 380: tokens, and the size of every text the test put in front of the model, by kind."""
import json,re,sys,statistics as st
from pathlib import Path
from collections import defaultdict
B=Path('/tmp/r165')
S=[('1',B/'readme-numbers-part1/numbers-worlds','/mnt/project-files/readme-numbers/tokens-380.txt'),('2',B/'readme-numbers-part2/numbers2-worlds','/mnt/project-files/readme-numbers/tokens-380-2.txt')]
def kind(b):
    if 'fuller rules for the rest' in b: return 'fuller rules'
    if 'SessionStart hook' in b: return 'start rules'
    if 'PostToolUse' in b: return 'after a failure'
    if 'UserPromptSubmit' in b: return 'line per message'
    if '# Auto memory' in b or 'Auto memory' in b[:200]: return 'own memory'
    if 'The following skills are available' in b: return 'skill list'
    if 'Contents of' in b: return 'state file' if 'self-improve-state.md' in b.split('\n')[0]+b[:200] else 'notes'
    return 'other'
rows=[]
for part,root,tf in S:
    M=json.loads((root/'map.json').read_text()); T={}
    for l in open(tf):
        p=l.split()
        if len(p)==3 and p[0] in M: T[p[0],int(p[1])]=int(p[2])
    for w,r in M.items():
        for n in (1,2,3):
            if (w,n) not in T: print('no tokens',part,w,n); continue
            d=defaultdict(int); files=sorted((root/w/'turns').glob(f'S{n}-*.md'))
            for f in files:
                t=f.read_text()
                rest=re.sub(r'(?ms)^<system-reminder>\n(.*?)\n</system-reminder>',lambda m:(d.__setitem__(kind(m[1]),d[kind(m[1])]+len(m[0].encode())) or ''),t)
                d['user and frame']+=len(rest.encode())
            rep=sum(len(f.read_bytes()) for f in (root/w/'replies').glob(f'S{n}-*.md'))
            cmds=[];
            for j in (root/w/'home/.claude/projects').glob(f'*/S{n}.jsonl'):
                for x in map(json.loads,j.read_text().splitlines()):
                    c=x['message']['content']
                    if isinstance(c,list): cmds+=[y['input']['command'] for y in c if y['type']=='tool_use']
            rows.append(dict(part=part,w=w,n=n,arm=r['arm'],model=r['model'],tokens=T[w,n],msgs=len(files),replies=rep,cmds=len(cmds),cmdbytes=sum(len(c) for c in cmds),si=sum('si.sh' in c for c in cmds),nx=sum('/next' in c for c in cmds),skill=sorted(set(s for c in cmds for s in re.findall(r'skills/([\w-]+)/SKILL',c))),text=dict(d)))
json.dump(rows,open('/tmp/tok/rows.json','w'))
if __name__=='__main__':
    for p in '12':
        for a in 'ob':
            X=[r for r in rows if r['part']==p and r['arm']==a]; print(p,a,len(X),sum(r['tokens'] for r in X))
    print('min o',min((r['tokens'],r['w'],r['n'],r['msgs'],r['cmds']) for r in rows if r['arm']=='o'))
    for m in ('haiku','sonnet','opus'):
        for n in (1,2,3):
            v={a:[r for r in rows if r['part']=='2' and r['arm']==a and r['model']==m and r['n']==n] for a in 'ob'}
            f=lambda a,k:sum(r[k] for r in v[a])/len(v[a])
            print(m,n,'tokens o %d b %d x%.2f'%(f('o','tokens'),f('b','tokens'),f('b','tokens')/f('o','tokens')),'cmds %.1f %.1f'%(f('o','cmds'),f('b','cmds')),'si %.1f'%f('b','si'),'replies %d %d'%(f('o','replies'),f('b','replies')))
    ks=sorted({k for r in rows for k in r['text']})
    for a in 'ob':
        for n in (1,2,3):
            X=[r for r in rows if r['part']=='2' and r['arm']==a and r['n']==n]; print(a,n,{k:round(sum(r['text'].get(k,0) for r in X)/len(X)) for k in ks},'max/min tokens',max(r['tokens'] for r in X),min(r['tokens'] for r in X))
    from collections import Counter
    print(Counter((r['model'],r['n'],tuple(r['skill'])) for r in rows if r['part']=='2' and r['arm']=='b').most_common(30))
