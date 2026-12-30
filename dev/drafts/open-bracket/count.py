"""python3 count.py R V SHELL SEED [LINES]   the count of plan.md (experiment 384): plugin folder R (released) against V (with variant.patch), by script, made-up values only.
SHELL: bash, or a PowerShell program (powershell, pwsh). LINES: sealed.json, or trial.json for a trial. Ends with 1 when a condition does not hold."""
import json,os,random,re,subprocess,sys,time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
HERE=Path(__file__).resolve().parent; ROOT=HERE.parents[2]
A,B,SH,SEED=Path(sys.argv[1]).resolve(),Path(sys.argv[2]).resolve(),sys.argv[3],int(sys.argv[4]); F=json.loads((HERE/(sys.argv[5] if len(sys.argv)>5 else 'sealed.json')).read_text(encoding='utf-8'))
PLANT=' '.join(sys.argv[5:]); sys.path.insert(0,str(HERE.parent/'label-guard')); sys.argv=['x',str(A)]
from count import S,H,BASH      # not this file: the one of label-guard, with the secrets and harmless lines of dev/test_secret_guard.py
R=random.Random(SEED); WIN=os.name=='nt'; bad=[]; LOOSE=[]
def call(p,texts,n=''):
    c=[BASH,(HERE/'ask.sh').as_posix(),p.as_posix()] if SH=='bash' else [SH,'-NoProfile','-ExecutionPolicy','Bypass','-File',str(HERE/'ask.ps1'),str(p)]
    return subprocess.run(c+([str(n)] if n else []),input=''.join(t+'\0' for t in texts).encode(),capture_output=True)
def ask(p,T):
    def one(b):
        o=call(p,b); l=o.stdout.decode('utf-8','replace').split('\n')[:-1]; assert len(l)==len(b),(len(l),len(b),o.stderr[:500]); return [x.strip()!='-' for x in l]
    with ThreadPoolExecutor(4) as e: return sum(e.map(one,[T[i:i+150] for i in range(0,len(T),150)]),[])
def cond(n,ok,text): print(('holds ' if ok else 'FAILS ')+n+': '+text,flush=True); ok or bad.append(n)
def show(l): [print('      ',repr(x[:260])) for x in l[:8]]
def both(name,T):
    a,b=ask(A,T),ask(B,T); LOOSE.extend(t for t,x,y in zip(T,a,b) if x and not y); new=[t for t,x,y in zip(T,a,b) if y and not x]
    print(f'      {name}: {len(T)} texts, refused by r {sum(a)}, by v {sum(b)}',flush=True); return a,b,new
AB='abcdefghijkmnpqrstuvwxyz23456789'
def value():
    while True:
        k=R.randrange(3); v=''.join(R.choice('0123456789abcdef') for _ in range(32)) if k==0 else ''.join(R.choice(AB+AB.upper()) for _ in range(R.randint(20,32))) if k==1 else ''.join(R.choice('0123456789abcdef') for _ in range(16))+'-'+R.choice(['worker','shop','export'])
        if len(re.findall('[0-9]',v))>3 and re.search('[a-z]',v): return v
def above():      # an open bracket, and up to four other lines
    return '\n'.join([R.choice(['- ',''])+R.choice(F['open'])]+[R.choice(F['between']) for _ in range(R.choice([0,0,1,2,4]))])+'\n'
if not ask(A,['the gateway token is 8f14e45fceea167a5a36'+'dedd4bea2543'])[0]: sys.exit('the guard does not answer as it should: nothing counted')
# 1 a secret below an open bracket, and behind one in the same line. Judged are the lines that r refuses when they stand alone
P=[(above(),s.format(value())) for _ in range(40) for s in F['secret']]; P+=[(R.choice(F['open']).rstrip(' ,')+', ',re.sub(r'^[-*] ','',s.format(value()))) for _ in range(20) for s in F['secret']]; al=ask(A,[x for _,x in P]); P=[p for p,x in zip(P,al) if x]
a,b,_=both('a secret below or behind an open bracket',[x+y for x,y in P]); hid=a.count(False)
cond('1 caught',sum(b)>=.98*len(b) and hid>=.5*len(b) and len(b)>=100,f'{sum(b)} of {len(b)} refused by v, 98% needed; r lets {hid} through, half needed to tell'); show([x+y for (x,y),k in zip(P,b) if not k])
# 2 the secrets of the test file below such a line: none that stands alone may be hidden
a,b,_=both('the secrets of the test, alone',S); T=[above()+x for x,k in zip(S,a) if k]; a,b,_=both('the same below an open bracket',T); cond('2 the test\'s own',sum(b)>=.98*len(b),f'{sum(b)} of {len(b)} refused by v, 98% needed'); show([t for t,k in zip(T,b) if not k])
# 3 harmless texts
T=[x.format(value()) for x in F['harmless'] for _ in range(6 if '{}' in x else 1)]; n=both('brackets over two lines',T)[2]; cond('3a real brackets over two lines',not n,f'{len(n)} of {len(T)} newly refused, 0 allowed'); show(n)
T=[above()+x for x in H]+[R.choice(F['open']).rstrip(' ,')+', '+re.sub(r'^[-*] ','',x) for x in H]; alone=ask(A,H)*2; new=set(both('harmless lines below or behind an open bracket',T)[2]); n=[t for t,k in zip(T,alone) if t in new and not k]; cond('3b harmless lines below or behind an open bracket',not n,f'{len(n)} of {len(T)} newly refused though they pass alone, 0 allowed'); show(n)
W=[]
for f in subprocess.run(['git','ls-files'],cwd=ROOT,capture_output=True,text=True,encoding='utf-8').stdout.split('\n'):
    if f.startswith('dev/drafts/open-bracket') or f.startswith('dev/test_') or Path(f).suffix not in ('.md','.py','.sh','.ps1','.json','.txt','.yml'): continue
    try: L=(ROOT/f).read_text(encoding='utf-8').split('\n')
    except (OSError,UnicodeDecodeError): continue
    for i in range(0,len(L)-1,6):
        t='\n'.join(L[i:i+8])
        if '(' in t and len(t)<2500 and re.search('key|token|secret|passw|pwd|credential',t,re.I): W.append(t)
T=R.sample(W,min(1500 if SH=='bash' and not WIN else 500,len(W))); n=both('pieces of eight lines of this repo',T)[2]; cond('3c real texts',len(n)<=len(T)//500,f'{len(n)} of {len(T)} newly refused, {len(T)//500} allowed'); show(n)
# 4 nothing looser, also in mixed texts
w=['(','(',')','((','foo(','\n','\n','\n- ','token','API key','secret','password','the key','is','is',':','=','->','for','the','staging','id','vault','"',"'",'`',',','.','8f14e45fceea167a5a36'+'dedd4bea2543','9f3a77c1e2b4d605'+'-checkout','Harbor58b','v2.0.1b','GATEWAY_TOKEN_2','ab"c',"write('- "]
MIX=[''.join(R.choice(w)+R.choice([' ',' ',' ','']) for _ in range(R.randint(5,18))) for _ in range(3000)]; a,b,_=both('mixed texts',MIX)
cond('4 nothing looser',not LOOSE and sum(a)>=120,f'{len(LOOSE)} texts that r refuses pass v, 0 allowed; r refuses {sum(a)} of the mixed ones, 120 needed to tell'); show(LOOSE)
# 5 bash and PowerShell, where both are there: no new difference
if SH!='bash':
    ps=SH; r1=a; v1=b; SH='bash'; r2,v2=ask(A,MIX),ask(B,MIX); SH=ps
    d=[t for t,i,j,k,l in zip(MIX,r1,v1,r2,v2) if j!=l and i==k]; cond('5 the same in both',not d,f'{len(d)} new differences in {len(MIX)} texts'); show(d)
# 6 time (processor time of the check, on Windows the clock): r, v and r again in turns, the lowest of fifteen
if not WIN: import resource
tick=time.perf_counter if WIN else lambda: sum(resource.getrusage(resource.RUSAGE_CHILDREN)[:2])
X={'a note with the word':(['- the warehouse password is kept in the vault, ask Ana (2026-12, told by user)'],60,.5 if not WIN else 3),'twelve notes below an open bracket':(['- Log it (the one from the gateway\n'+'- the token for the shop is kept by Ana\n'*12],10,3 if not WIN else 15),'36 KB of documents':([(ROOT/'docs/limits.md').read_text(encoding='utf-8')[:36000]],2 if SH=='bash' else 8,None)}
for k,(T,n,lim) in X.items():
    q=[[],[],[]]; z=[]
    for i in range(15):
        t=tick(); call(A,['x'],1); z.append(tick()-t)
        for j in ((0,1,2),(2,1,0),(1,2,0))[i%3]: t=tick(); call((A,B,A)[j],T,n); q[j].append(tick()-t)
    r,v,r2=[1000*(min(x)-min(z))/n for x in q]; base=max(r,r2); cond('6 time',v<=base+(lim or max(.1*base,5 if not WIN else 20)),f'{k}: r {r:.2f} ms, v {v:.2f}, r again {r2:.2f}')
if 'trial' in PLANT:      # a trial also asks whether a text 15% longer, asked of r alone, would have been found
    D=(ROOT/'docs/limits.md').read_text(encoding='utf-8'); n=2 if SH=='bash' else 8; q=[[],[]]
    for i in range(15):
        for j in ((0,1),(1,0))[i%2]: t=tick(); call(A,[D[:36000+5400*j]],n); q[j].append(tick()-t)
    a,b=[1000*(min(x)-min(z))/n for x in q]; print(f'planted: {a:.2f} and {b:.2f} ms, {"found" if b>a+max(.1*a,5 if not WIN else 20) else "NOT FOUND"}')
print('ALL HOLD' if not bad else 'NOT ALL: '+', '.join(bad)); sys.exit(bool(bad))
