"""python3 count.py R V SHELL SEED [FORMS]   the count of plan.md: plugin folder R (released) against V (with variant.patch), by script, made-up values only.
SHELL: bash, or a PowerShell program (powershell, pwsh). FORMS: sealed.json, or trial.json for a trial. Ends with 1 when a condition does not hold."""
import json,os,random,re,subprocess,sys,time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
HERE=Path(__file__).resolve().parent; ROOT=HERE.parents[2]
A,B,SH,SEED=Path(sys.argv[1]).resolve(),Path(sys.argv[2]).resolve(),sys.argv[3],int(sys.argv[4]); F=json.loads((HERE/(sys.argv[5] if len(sys.argv)>5 else 'sealed.json')).read_text(encoding='utf-8'))
sys.path.insert(0,str(HERE.parent/'label-guard')); sys.argv=['x',str(A)]
from count import S,H,op,sh,s,BASH      # not this file: the one of label-guard
R=random.Random(SEED); WIN=os.name=='nt'; bad=[]
def call(p,texts,n=''):
    c=[BASH,(HERE/'ask.sh').as_posix(),p.as_posix()] if SH=='bash' else [SH,'-NoProfile','-ExecutionPolicy','Bypass','-File',str(HERE/'ask.ps1'),str(p)]
    return subprocess.run(c+([str(n)] if n else []),input=''.join(t+'\0' for t in texts).encode(),capture_output=True)
def ask(p,T):
    def one(b):
        o=call(p,b); l=o.stdout.decode('utf-8','replace').split('\n')[:-1]; assert len(l)==len(b),(len(l),len(b),o.stderr[:500]); return [x.strip()!='-' for x in l]
    with ThreadPoolExecutor(4) as e: return sum(e.map(one,[T[i:i+300] for i in range(0,len(T),300)]),[])
def cond(n,ok,text): print(('holds ' if ok else 'FAILS ')+n+': '+text,flush=True); ok or bad.append(n)
def both(name,T):
    a,b=ask(A,T),ask(B,T); lo=[t for t,x,y in zip(T,a,b) if x and not y]; new=[t for t,x,y in zip(T,a,b) if y and not x]
    print(f'      {name}: {len(T)} texts, refused by r {sum(a)}, by v {sum(b)}',flush=True); LOOSE.extend(lo); return a,b,new
def value():
    while True:
        v=''.join(R.choice('ABCDEFGHJKLMNPQRSTUVWXYZabcdefghijkmnpqrstuvwxyz23456789') for _ in range(R.randint(10,14)))
        if R.random()<.3: v=v[:4]+R.choice('!-#%+')+v[4:]
        if len(re.findall('[0-9]',v))>1 and len(re.findall('[a-z]',v))>1: return v
LOOSE=[]
# 0 the text reaches the guard as a saved note does, "<" as \\u003c: r refuses this one then, in bash and in PowerShell, and lets it through otherwise
if not ask(A,['password <: Hd9sKv'+'3nPxQ7'])[0]: sys.exit('the guard is not asked as the plugin asks it: nothing counted')
# 1 a password behind a first name. Judged are the lines whose second part r refuses when it stands alone
P=[]
for a in F['first']:
    for b in F['second']: P.append((a,b.format(value())))
al=ask(A,[b for a,b in P]); P=[p for p,x in zip(P,al) if x]; a,b,_=both('a password behind a first name',[f'{x} {y}' for x,y in P])
hid=a.count(False); cond('1 caught',sum(b)>=.95*len(b) and hid>=20,f'{sum(b)} of {len(b)} refused by v, 95% needed; r lets {hid} of them through, 20 needed to tell')
for (x,y),k in zip(P,b): k or print('      let through:',x,y)
# 2 the openings of label-guard/count.py
T=[f'{o} {x}' for o in op for x in sh]; a,b,_=both('the openings',T); left=[t for t,x in zip(T,b) if not x and 'db login: admin' not in t]
cond('2 openings',sorted(left)==sorted(f'{o} The token is {s}{s}' for o in ('Staging db (see below:','Credentials (vault:')),f'let through by v besides "db login: admin / x": {len(left)}, the two tokens behind an open bracket allowed')
# 3 harmless lines
repo=set()
for f in subprocess.run(['git','ls-files'],cwd=ROOT,capture_output=True,text=True).stdout.split('\n'):
    if f.startswith('dev/drafts/two-names') or Path(f).suffix not in ('.md','.py','.sh','.ps1','.json','.txt','.yml'): continue
    try: repo|={l.strip() for l in (ROOT/f).read_text(encoding='utf-8').split('\n') if re.search('passw|passphrase',l,re.I) and len(l)<3000}
    except (OSError,UnicodeDecodeError): pass
old=[]
for n,T in (('harmless lines of the test',H),('two of them, one under the other',[x+'\n'+y for x in ["The password manager is 1Password","Password reset lives at forgot-password"] for y in H]+[x+'\n'+y for x,y in zip(H,H[1:]+H[:1])]),
            ('behind the openings, 900 drawn',R.sample([f'{o} {x}' for o in op for x in H],900)),('lines of this repo with the word',sorted(repo))): old+=both(n,T)[2]
cond('3a harmless, known',not old,f'{len(old)} newly refused, 0 allowed'); [print('      ',repr(x[:200])) for x in old[:9]]
T=F['harmless']; new=both('harmless, fresh',T)[2]
tail=lambda t: [t[m.start():] for m in re.finditer(r'passw(or)?d|passphrase',t,re.I)][1:]; alone=[any(ask(A,tail(t) or [''])) for t in new]
cond('3b harmless, fresh',len(new)<=2 and all(alone),f'{len(new)} of {len(T)} newly refused, 2 allowed; r refuses {sum(alone)} of them without the first name, all needed'); [print('      ',x) for x in new]
# 4 nothing looser, also in mixed texts
W=['password','Password','1Password','passwd','passphrase','(password','DB_PASSWORD','staging-password','`password`','token','API key','secret','login','the','db','for','is','id','vault','manager','policy',':',':','=','is',' - ','\n','(',')','"',',','.','<','>',s,'(Hd9sKv3nPxQ7)','Harbor58b',s+s,'v2.0.1b','ab"c','https://a:b9c8d7e6@h/']
MIX=[''.join(R.choice(W)+R.choice([' ',' ',' ','',': ']) for _ in range(R.randint(3,14))) for _ in range(3000)]; a,b,_=both('mixed texts',MIX); both('secrets of the test',S+R.sample([f'{o} {x}' for o in op for x in S],900))
cond('4 nothing looser',not LOOSE and sum(a)>=500,f'{len(LOOSE)} texts that r refuses pass v, 0 allowed'); [print('      ',repr(x[:200])) for x in LOOSE[:9]]
# 5 bash and PowerShell, only where both are there: what bash refuses and PowerShell not, by v, is so by r too
if SH!='bash':
    ps=SH; Q=MIX+[f'{o} {x}' for o in op for x in sh]; r1,v1=ask(A,Q),ask(B,Q); SH='bash'; r2,v2=ask(A,Q),ask(B,Q); SH=ps
    d=[t for t,i,j,k,l in zip(Q,r1,v1,r2,v2) if l and not j and not (k and not i)]; cond('5 the same in both',not d,f'{len(d)} new differences in {len(Q)} texts'); [print('      ',repr(x)) for x in d[:9]]
# 6 time, r, v and r again in turns, the lowest of nine (told only: of three)
X={'a note with the word':(['- the warehouse password is kept in the vault, ask Ana (2026-12, told by user)'],60,.5 if not WIN else 3),'a note with two names':(['- Kept in 1Password: password for the db is with Ana (2026-12, told by user)'],40,1.5 if not WIN else 8),
   '36 KB of documents':([(ROOT/'docs/limits.md').read_text(encoding='utf-8')[:36000]],3 if SH=='bash' else 12,None),'told only, 6 KB of lines with two names':(['- Kept in 1Password: password for the db is with Ana\n'*110],1,-1)}
for k,(T,n,lim) in X.items():
    q=[[],[],[]]; z=[]
    for i in range(9 if lim!=-1 else 3):
        t=time.perf_counter(); call(A,['x'],1); z.append(time.perf_counter()-t)
        for j in ((0,1,2),(2,1,0),(1,2,0))[i%3]: t=time.perf_counter(); call((A,B,A)[j],T,n); q[j].append(time.perf_counter()-t)
    r,v,r2=[1000*(min(x)-min(z))/n for x in q]; line=f'{k}: r {r:.2f} ms, v {v:.2f}, r again {r2:.2f}'; base=max(r,r2)
    if lim==-1: print('      '+line)
    else: cond('6 time',v<=base+(lim if lim else max(.05*base,5 if not WIN else 20)),line)
print('ALL HOLD' if not bad else 'NOT ALL: '+', '.join(bad)); sys.exit(bool(bad))
