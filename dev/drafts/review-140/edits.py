# random notes folders, random edits as the page copies them, straight to the prompt hook. Checks: only the named line changes, all else stays, undo gives it back
import sys,os,random,json,subprocess,tempfile,shutil,collections
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor
ver,seed,N=sys.argv[1],int(sys.argv[2]),int(sys.argv[3]);MODE=sys.argv[4] if len(sys.argv)>4 else "auto"
RV=os.environ["RV"];P=RV+f"/{ver}/plugin";SI=P+"/hooks/si.sh";MARK="<!-- managed by self-improve -->"
def run(h,*a,inp=""):
    e={"PATH":os.environ["PATH"],"HOME":str(h),"CLAUDE_PLUGIN_ROOT":P,"SELF_IMPROVE_TODAY":"2026-12-08","LANG":"en_US.UTF-8"}
    r=subprocess.run(["bash",SI,*a],cwd=h/"proj",env=e,input=inp.encode(),capture_output=True,timeout=60);return r.stdout.decode()+("STDERR "+r.stderr.decode() if r.stderr else "")
NAMES=[*(["My_Tool"] if sys.platform=="darwin" else ["My_Tool","my-tool","my_tool"]),"node.js","a b","repo","portkey","é","x--y","-lead","about-me","a[b]c","a*b","claude","x.md"]
def page_notes(c):      # (path, note) as the page has them, a note that goes on in indented lines as one
    import re
    t=(c/"self-improve/notes.html").read_text();d=json.JSONDecoder().raw_decode(t[re.search(r'\{"[a-z]+":',t[t.index('type="application/json"'):]).start()+t.index('type="application/json"'):])[0]
    return [(g["path"],l) for g in d["files"] for l in g["lines"] if l[:1]=="-" and l[1:2].isspace() and l[1:].strip()]
def parts(l,ls):      # the lines of the file that make up this note
    for i in range(len(ls)):
        for n in range(1,4):
            q=ls[i:i+n]
            if q and all(x[:1].isspace() and x.strip() for x in q[1:]) and collections.Counter(" ".join(q).split())==collections.Counter(l.split()): return q
def world(i):
    R=random.Random(seed*10007+i);h=Path(tempfile.mkdtemp(prefix="ed-",dir=RV));c=h/".claude";(c/"rules").mkdir(parents=True);(c/"self-improve/notes").mkdir(parents=True);(h/"proj").mkdir()
    (c/"self-improve/settings.md").write_text(f"mode: {MODE}\nloaded_notes: {R.choice([0,0,3000,200])}\n")
    W=["use the gateway","deploys go on Fridays","deploys go on Fridays and Mondays","keep `a*b` out","[x] is $HOME","a \\n stays","tabs\there","  spaced   words","ends with \\","quote \"q\" 'r'","100% (sure)","Use The Gateway","äöü ẞ","proposed: a thing","(unanswered) x","- nested"]
    SUF=[" (2026-11, told by user)"]*3+[" (2026-11, found by Claude, check: `ls`)"," (2026-11, told by user, until March)",""," (since 2026-10-02, told by user)"]
    files={}
    for n in R.sample(NAMES,R.randint(2,5)):
        for d in R.choice([["rules"],["rules"],["self-improve/notes"],["rules","self-improve/notes"]]):
            ls=[R.choice(["- ","- ","- ","-   ","-\t"])+w+R.choice(SUF) for w in R.sample(W,R.randint(1,5))]
            if R.random()<.3: ls.insert(R.randint(0,len(ls)),R.choice(["","own text","# head"]))
            for q in range(R.choice([0,1,1,2,3])): ls.insert(R.randint(1,len(ls)),R.choice(["  goes on ","    and more ","\t- nested "])+f"{n}{q}{'r' if d=='rules' else 'c'}")
            f=c/d/f"{n}.md";f.write_text("\n".join([MARK,f"# {n}","",*ls])+R.choice(["\n","\n",""]));files[f]=ls
    run(h,"page",str(h/"proj"));key=(c/"self-improve/page.key").read_text().strip()
    def snap(): 
        o={}
        for d in ("rules","self-improve/notes"):
            for f in sorted((c/d).glob("*.md")):
                if f.name=="self-improve-index.md": continue
                o.setdefault(f.name,[]).extend(l for l in f.read_text().split("\n") if l.strip() and l!=MARK and not l.startswith("# "))
        return o
    before=snap();flat=lambda s:" ".join(s.split())
    cand=page_notes(c)
    if not cand: shutil.rmtree(h);return ("none",)
    f,l=R.choice(cand);f=Path(f);op=R.choice(["remove","change"]);new="brand new words "+str(i)
    # the page: text is the line; path with the rules folder
    path=str(c/"rules"/f.name)
    # as the page: jlines makes control characters blanks; the page flattens it
    t=f"Save these edits from my notes page ({key}):\n#e{i} {op} {path}\nold {flat(l)}\n"+(f"new {new}\n" if op=="change" else "")+"End of the edits."
    inp=json.dumps({"session_id":"s1","cwd":str(h/"proj"),"hook_event_name":"UserPromptSubmit","prompt":t},ensure_ascii=False)
    out=run(h,"prompt",inp=inp)
    if "page-edit`" in out: out+=run(h,"page-edit")
    after=snap();res="changed" if after!=before else "refused"
    exp=collections.Counter((n,x) for n,v in before.items() for x in v);got=collections.Counter((n,x) for n,v in after.items() for x in v)
    gone=exp-got;come=got-exp;msg=out[-420:]
    bad=None
    # a line that stood in both folders counts as one
    gone_=[g for g in gone if g not in got];
    if "STDERR" in out: bad="stderr"
    elif res=="changed" and gone_ and (any(g[0]!=f.name for g in gone_) or collections.Counter(w for g in gone_ for w in g[1].split())!=collections.Counter(l.split())): bad="another line went"
    elif "Saved" in out and not gone_: bad="says saved, line is still there"
    elif gone_ and "Saved" not in out: bad="gone, not said"
    elif op=="change" and gone_ and not any(n==f.name and new in x for n,x in come): bad="new words missing"
    elif [x for x in come if new not in x[1] and x not in exp]: bad="lines came"
    if not bad and gone_:
        mid=snap();u=run(h,"undo",*(["--answer","edited on the notes page"] if MODE=="ask" else []));back=snap()
        a=lambda s:{n:sorted(w for x in set(v) for w in x.split()) for n,v in s.items() if v}
        if MODE!="ask" and a(back)!=a(before): bad="undo differs: "+u[-300:]+str({n:(a(before).get(n),a(back).get(n)) for n in set(a(before))|set(a(back)) if a(before).get(n)!=a(back).get(n)})
    shutil.rmtree(h)
    return (bad or ("ok "+res),f.parent.name+"/"+f.name,op,repr(l),(msg[-120:] if res=="refused" else "")+(" GONE "+str(gone_)+" COME "+str(come) if bad else ""))
with ThreadPoolExecutor(4) as ex: rs=list(ex.map(world,range(N)))
print(ver,MODE,collections.Counter(r[0].split(":")[0] for r in rs))
seen=collections.Counter()
for r in rs:
    k=r[0].split(":")[0]
    if k in("ok changed","none"):continue
    if k=="ok refused": k+=r[4].split("Not saved")[-1][-90:]
    seen[k]+=1
    if seen[k]<=2: print("--",*r,sep="\n   ")
