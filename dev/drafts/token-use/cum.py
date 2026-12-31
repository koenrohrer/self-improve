"""What is worked out from the saved sessions of part 2: the end size split by cause, and an estimate of all steps together."""
import json, numpy as np
R=[r for r in json.load(open('/tmp/tok/rows2.json')) if r['part']=='2']
B=4.2   # bytes in a token, assumed
mean=lambda X,f:np.mean([f(r) for r in X])
tot={'fixed at the start':0,'with the messages':0,'notes and state':0,'skills read':0,'rest':0}; D=0
FX=('skill list','start rules'); MS=('line per message','fuller rules'); NT=('notes','state file')
for m in ('haiku','sonnet','opus'):
  for n in (1,2,3):
    b=[r for r in R if r['arm']=='b' and r['model']==m and r['n']==n]; o=[r for r in R if r['arm']=='o' and r['model']==m and r['n']==n]
    g=lambda ks:sum(mean(b,lambda r:r['text'].get(k,0))-mean(o,lambda r:r['text'].get(k,0)) for k in ks)/B
    d=mean(b,lambda r:r['tokens'])-mean(o,lambda r:r['tokens']); p=[g(FX),g(MS),g(NT),mean(b,lambda r:r['skb'])/B]; p.append(d-sum(p))
    print(m,n,'extra',round(d),dict(zip(tot,[round(x) for x in p])))
    D+=d*16
    for k,x in zip(tot,p): tot[k]+=x*16
print('part 2, extra',round(D),{k:f'{v/1e6:.2f}M {100*v/D:.0f}%' for k,v in tot.items()})
for m in ('haiku','sonnet','opus',None):
    X=[r for r in R if m in (None,r['model'])]; o=sum(r['tokens'] for r in X if r['arm']=='o'); b=sum(r['tokens'] for r in X if r['arm']=='b'); print(m,'end size x%.2f'%(b/o),'shell commands x%.2f'%(sum(r['cmds'] for r in X if r['arm']=='b')/sum(r['cmds'] for r in X if r['arm']=='o')))
for s in (8000,10000,12000,14000):
    o=[r for r in R if r['arm']=='o']; b=[r for r in R if r['arm']=='b']
    # each step sends the whole conversation; it grows evenly from the start to the end; steps = shell commands + 1 per message
    fixed=lambda r:(sum(r['text'].get(k,0) for k in FX+NT))/B
    f=lambda X:sum((r['cmds']+r['msgs'])*(s+fixed(r)+r['tokens'])/2 for r in X)
    c=lambda X:sum(1.25*(r['tokens'])+.1*(r['cmds']+r['msgs'])*(s+fixed(r)+r['tokens'])/2 for r in X)
    print('start',s,'all steps x%.2f'%(f(b)/f(o)),'own %.0fM plugin %.0fM'%(f(o)/1e6,f(b)/1e6),'input priced with the cache x%.2f'%(c(b)/c(o)))
# leaving out: third-session look back
w=[r for r in R if r['arm']=='b']; s12=[r for r in w if r['n']<3]; o12=[r for r in R if r['arm']=='o' and r['n']<3]
print('without the third sessions x%.2f'%(sum(r['tokens'] for r in s12)/sum(r['tokens'] for r in o12)))
