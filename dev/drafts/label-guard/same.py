"""python3 same.py SLOW FAST SEED BATCHES   do two versions of guard_each refuse the same texts? 40 made-up ones in each batch"""
import os,random,subprocess,sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
A,B2,seed,N=os.path.abspath(sys.argv[1]),os.path.abspath(sys.argv[2]),int(sys.argv[3]),int(sys.argv[4]); sys.argv=['x',A]
from count import S,H,BASH
R=random.Random(seed)
TP=['gw','vault','request-id','release-notes','deploy','pathlib','passwords']; OP=['','','The login for the build is ','Bearer ','see (x: ','call "','It says: ','Kept in 1Password: ','basic ','For Ana, ','id ','https://a:b@c.de/ ']
def item():
    x=R.choice(S if R.random()<.25 else H); 
    if R.random()<.3: x=x.split(':')[-1].split('=')[-1].strip() or x      # the value without its name
    x=R.choice(OP)+x
    if R.random()<.15: x+='\n  '+R.choice(S+H*3)
    return f"- [{R.choice(TP)}] {x}" if R.random()<.5 else '- '+x+R.choice(['',' (2026-11, told by user)'])
def run(p,b): 
    o=subprocess.run([BASH,Path(__file__).with_name('same.sh').as_posix(),Path(p).as_posix()],input=''.join(t+'\0' for t in b).encode(),capture_output=True).stdout.decode().split(); return o[0],set(map(int,o[1:]))
def one(b): return b,run(A,b),run(B2,b)
B=[[item() for _ in range(40)] for _ in range(N)]; tot=ref=0; bad=[]; import re
W=re.compile(r'pass|pw|secret|token|key|credential|auth|verifier|salt|nonce|seed|pat',re.I); joint=jr=0
with ThreadPoolExecutor(4) as e:
    for b,x,y in e.map(one,B):
        tot+=len(b); ref+=len(x[1]); 
        for i,t in enumerate(b):
            if not W.search(t) and not re.search(r'[^\n -~]|[\\<{]',t): joint+=1; jr+=i in x[1]
        if x!=y: bad.append([(b[i],i in x[1]) for i in x[1]^y[1]])
print('texts',tot,'refused by the slow form',ref,'| judged together',joint,'of them secrets',jr,'| batches that differ',len(bad)); print(bad[:3])
