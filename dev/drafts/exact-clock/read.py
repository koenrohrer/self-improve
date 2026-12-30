"""read.py FOLDER [JOBS]: judges the output of the jobs (one .txt each) by plan.md, conditions 1 and 2."""
import json,re,statistics as S,sys
from pathlib import Path
want=int(sys.argv[2]) if len(sys.argv)>2 else 20; F=sorted(Path(sys.argv[1]).glob('*.txt')); R=[json.loads(m) for f in F for m in re.findall(r'RUN (\{.*\})',f.read_text(encoding='utf-8',errors='replace'))]; good=True
for a in ('main','main+161','384','384+161'):
    X=[r for r in R if r['arm']==a]; ok=[r for r in X if 'broken' not in r]; cut=sum(r['stopped']>0 for r in ok); fail=sum(r['passed']!=r['of'] for r in ok); h=[r['hook_secs'] for r in ok] or [99]; l=[r['last_look_begins'] for r in ok] or [99]
    print(f"{a}: runs {len(X)}, broken {len(X)-len(ok)}, stopped before the last edit {cut}, check failed {fail}; hook median {S.median(h):.2f} s, slowest {max(h):.2f}; last look begins median {S.median(l):.2f}, latest {max(l):.2f}; bash's clock said 3 at a look in {sum(r['whole_seconds_then']>=3 for r in ok)}")
    if '161' in a: good&=len(ok)==want and not cut and not fail and max(h)<5
print('conditions 1 and 2:','held' if good else 'NOT held')
