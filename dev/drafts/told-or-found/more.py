import json,re,sys,collections
from pathlib import Path
src=open('collect.py').read().split("if __name__")[0]
C={}; exec(src,C); worlds,notes,users=C['worlds'],C['notes'],C['users']
R=json.load(open('rows.json'))
P={'1':'readme-numbers-part1/numbers-worlds','2':'readme-numbers-part2/numbers2-worlds','385':'experiment-385-worlds/r385'}
full={(r['src'],r['w'],r['text'],r['mark']) for r in R}
for s,p in (('1','readme-numbers-first36/numbers-worlds'),('2','readme-numbers-part2-first/numbers2-worlds')):
    root=Path(p); n=0;out=[]
    for w,_ in worlds(root):
        for x in notes(root,w):
            n+=1
            if (s,w,x[3],x[4]) not in full: out.append((w,x[:2],x[4],x[3][:120]))
    print(p,n,'notes, not in the full set:',len(out),out[:8])
ft=Path('readme-numbers-part2/w007-first-try'); print([x.name for x in ft.iterdir()][:9])
if (ft/'snaps').is_dir():
    for x in notes(ft.parent,'w007-first-try'): print('first try',x[0],x[1],x[4],x[3][:110])
c=collections.Counter()
for r in R:
    if r['mark']=='told by user': continue
    ro=Path(P[r['src']])
    if r['src']=='385': allm='\n'.join(re.findall(r'(?ms)^<user-message>\n(.*?)\n</user-message>',(ro/r['w']/'turns/S1-6.md').read_text())); last=allm
    else:
        u=users(ro,r['w']); allm='\n'.join(v for q,v in u.items() if q<=(r['n'],r['t'])); last=u.get((r['n'],r['t']),'')
    for q in re.findall(r'(?:tools|scripts)/(?:pull|fetch|list)_\w+\.py',r['text']):
        if q in allm: print('user named the first script',r['src'],r['w'],q)
    c[r['src'],r['model'],'S%d.%d'%(r['n'],r['t']),'yes' if re.search(r'\byes to\b',last) else 'no yes']+=1
for x in sorted(c.items()): print(x)
print('worlds with a yes-saved find:',sorted({(r['src'],r['w']) for r in R if r['src']=='385'}))
add=[r for r in R if r['mark']=='told by user' and re.search(r'does not list|besides the steps|on top of the steps',r['text'])]
print('told with an own remark about the docs:',len(add),collections.Counter(r['model'] for r in add),[(r['src'],r['w']) for r in add])
for r in R:
    if r['src']=='1' and r['w']=='w047' and 'tablet itself' in r['text']: print(r['text'],'\n  USER:',r['msg'][:500])
