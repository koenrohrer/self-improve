import json,re
from pathlib import Path
import numpy as np
R=json.load(open('rows.json')); roots={'1':Path('/tmp/r165/readme-numbers-part1/numbers-worlds'),'2':Path('/tmp/r165/readme-numbers-part2/numbers2-worlds')}
for r in R:
    w=roots[r['part']]/r['w']; cm=[]
    for j in (w/'home/.claude/projects').glob(f"*/S{r['n']}.jsonl"):
        for x in map(json.loads,j.read_text().splitlines()):
            c=x['message']['content']
            if isinstance(c,list): cm+=[y['input']['command'] for y in c if y['type']=='tool_use']
    a='\n'.join(cm); P=w/f"plugins/S{r['n']}/skills"; sk=set()
    for s in ('capture-knowledge','skill-upkeep','digest','look-back'):
        if f'skills/{s}/SKILL.md' in a: sk.add(s)
    if re.search(r'si\.sh["\']?\s+note\b',a): sk.add('capture-knowledge')
    if 'try-skill' in a or re.search(r'drafts/[\w-]+',a): sk.add('skill-upkeep')
    if re.search(r'si\.sh["\']?\s+sessions\b',a): sk|={'digest','look-back'}
    r['sk']=sorted(sk); r['skb']=sum((P/s/'SKILL.md').stat().st_size for s in sk if (P/s/'SKILL.md').exists())
    r['week']=int('digest' in sk or 'look-back' in sk); r['txt']=sum(r['text'].values()); r['fail']=0
json.dump(R,open('rows2.json','w'))
def fit(X,cols,label):
    A=np.array([[1]+[f(r) for _,f in cols] for r in X],float); y=np.array([r['tokens'] for r in X],float)
    b,*_=np.linalg.lstsq(A,y,rcond=None); e=y-A@b; s=np.sqrt(e@e/(len(y)-A.shape[1])); se=s*np.sqrt(np.diag(np.linalg.pinv(A.T@A)))
    print(label,'n',len(X),'R2 %.2f'%(1-e@e/((y-y.mean())@(y-y.mean()))),'sd %d'%s,' '.join(f'{n} {v:.3g}±{2*z:.2g}' for n,v,z in zip(['base']+[c[0] for c in cols],b,se)))
    return b
cols=[('text/byte',lambda r:r['txt']),('skill/byte',lambda r:r['skb']),('cmds',lambda r:r['cmds']),('cmdbyte',lambda r:r['cmdbytes']),('look-back',lambda r:r['week'])]
for m in ('haiku','sonnet','opus'):
    X=[r for r in R if r['model']==m]; fit(X,cols,m)
    fit([r for r in X if r['arm']=='o'],[c for c in cols if c[0] not in('skill/byte','look-back')],m+' own')
for p in '12':
  for m in ('haiku','sonnet','opus'):
    for n in (1,2,3):
        X=[r for r in R if r['part']==p and r['arm']=='b' and r['model']==m and r['n']==n]; o=[r for r in R if r['part']==p and r['arm']=='o' and r['model']==m and r['n']==n]
        d=lambda k:np.mean([r[k] for r in X])-np.mean([r[k] for r in o])
        print(p,m,n,'extra tokens %d = text bytes %d, skill bytes %d, commands %.1f, command bytes %d; week %.0f%%'%(d('tokens'),d('txt'),d('skb'),d('cmds'),d('cmdbytes'),100*np.mean([r['week'] for r in X])))
X=[r for r in R if r['part']=='2' and r['arm']=='b' and r['n']==3]
for wk in (0,1):
    Y=[r for r in X if r['week']==wk]; print('S3 look-back',wk,len(Y),np.mean([r['tokens'] for r in Y]) if Y else '',[ (m,sum(r['model']==m for r in Y)) for m in ('haiku','sonnet','opus')])
