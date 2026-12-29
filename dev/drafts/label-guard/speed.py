"""python3 speed.py OLD NEW   times Codex's start, an import list and a save with both plugins"""
import os,sys,time,statistics,random; A,B=[os.path.abspath(x) for x in sys.argv[1:3]]; sys.argv=['x',A]
from count import *; import count
R=random.Random(3); W='deploys gateway staging friday tokens budget alarm region cluster tags release owner queue ticket nightly mirror'.split()
for n,two in ((20,0),(60,0),(60,1),(200,0)):
    f=M+''.join(f"- {' '.join(R.sample(W,8))} {i}{U}\n"+('  except on fridays\n' if two and i%3==0 else '') for i in range(n)); q={A:[],B:[]}
    ts={p:T({'.claude/rules/gw.md':f,'w/CLAUDE.md':'# R\n\n## Build\n\n'+'\n'.join('- '+' '.join(R.sample(W,8))+f' {i}' for i in range(n))+'\n'}) for p in (A,B)}; im={A:[],B:[]}; sv={A:[],B:[]}
    for i in range(int(os.environ.get('ROUNDS','12'))):
        for p in ((A,B) if i%2 else (B,A)):
            count.PL=Path(p); ts[p].e['CLAUDE_PLUGIN_ROOT']=p; t=time.time(); assert ts[p].codex(),'no notes'; q[p].append(time.time()-t); t=time.time(); ts[p].run('import'); im[p].append(time.time()-t); t=time.time(); ts[p].run('note','new',text='fact %d'%i); sv[p].append(time.time()-t)
    print(n,'notes','with second lines' if two else '','| codex start %.0f -> %.0f ms'%tuple(1000*statistics.median(q[p]) for p in (A,B)),'| import %.0f -> %.0f'%tuple(1000*statistics.median(im[p]) for p in (A,B)),'| save %.0f -> %.0f'%tuple(1000*statistics.median(sv[p]) for p in (A,B)),flush=True)
