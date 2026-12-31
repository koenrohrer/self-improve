import json,re,statistics as S
from pathlib import Path
P=[]
for f in sorted((Path(__file__).parent/'raw').glob('*.txt')):
    d={(x:=json.loads(m))['arm']:x for m in re.findall(r'RUN (\{.*\})',f.read_text(encoding='utf-8',errors='replace'))}; P.append((f.stem,d)); print(f.stem,*[f"{k}{d[k]['order']}: {d[k]['passed']}/{d[k]['of']} hook {d[k]['hook_secs']} s, looks {d[k]['looks_done']}, last done {d[k]['last_look_done_at']}, clock {d[k]['whole_seconds_at_last_look']}, not reached {d[k]['edits_not_reached']} |" for k in 'rv'])
print()
for k in 'rv': print(k,'runs',len(P),'failed',sum(d[k]['passed']!=d[k]['of'] for _,d in P),'| runs with edits not reached',sum(d[k]['edits_not_reached']>0 for _,d in P),'| clock at last look',sorted(d[k]['whole_seconds_at_last_look'] for _,d in P))
for w in ('hook_secs','first_look_at','last_look_done_at'):
    a={k:[d[k][w] for _,d in P] for k in 'rv'}; D=[y-x for x,y in zip(a['r'],a['v'])]; print(w,*[f"{k}: median {S.median(a[k]):.2f} slowest {max(a[k]):.2f}" for k in 'rv'],f"| v minus r: median {S.median(D):+.2f}, from {min(D):+.2f} to {max(D):+.2f}, v slower in {sum(x>0 for x in D)} of {len(D)}")
for o,n in (('r',1),('v',1)): X=[d['v']['last_look_done_at']-d['r']['last_look_done_at'] for _,d in P if d[o]['order']==1]; print(o,'first:',len(X),f'v minus r, last look, median {S.median(X):+.2f}')
print()
Q=[d for _,d in P if d['v']['edits_not_reached']==0==d['r']['edits_not_reached']]
for w in ('hook_secs','last_look_done_at'): D=[d['v'][w]-d['r'][w] for d in Q]; print('without the 2 pairs that were cut short,',w,len(Q),'pairs, v minus r: mean',round(S.mean(D),3),'median',round(S.median(D),3))
for k in 'rv': print(k,'last look done later than 2.0 s after the start:',sum(d[k]['last_look_done_at']>2 for _,d in P),'of 20')
for i in (1,2): print('run number',i,'on its machine: failed',sum(d[k]['passed']!=d[k]['of'] for _,d in P for k in 'rv' if d[k]['order']==i),'| hook median',round(S.median([d[k]['hook_secs'] for _,d in P for k in 'rv' if d[k]['order']==i]),2))
from math import comb
print('chance that 2 failures in 40 runs both fall on v by luck alone:',round(comb(20,2)/comb(40,2),2))
