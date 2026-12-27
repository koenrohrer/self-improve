"""Topics that lie in both notes folders, a small budget for loaded notes, and a row of note, replace, remove and undo commands. After each step the notes that are there (over both folders) are compared with what the command said.
both.py old|new SEED N"""
import sys,os,random,subprocess,tempfile,shutil,collections
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor
RV=os.environ["RV"];ver,seed,N=sys.argv[1],int(sys.argv[2]),int(sys.argv[3]);P=f"{RV}/{ver}/plugin";MARK="<!-- managed by self-improve -->"
def world(i):
    R=random.Random(seed*9973+i);h=Path(tempfile.mkdtemp(prefix="bo-",dir=RV));c=h/".claude";A,B=c/"rules",c/"self-improve/notes";A.mkdir(parents=True);B.mkdir(parents=True);(h/"proj").mkdir()
    bud=R.choice([0,300,600,3000]);(c/"self-improve/settings.md").write_text(f"mode: auto\nloaded_notes: {bud}\n"+R.choice(["","pin: t0\n"]))
    n=0
    for t in range(R.randint(2,4)):
        base=[]
        for d in R.choice([[A],[B],[A,B],[A,B]]):
            ls=[l for l in base if R.random()<.6]
            for _ in range(R.randint(1,4)): n+=1;ls.append(f"- fact {n}x on thing{n} here"+R.choice([" (2026-11, told by user)"," (2026-11, found by Claude, check: `ls`)",""]))
            if R.random()<.3: n+=1;ls.append(f"own words {n}x")
            base=ls;(d/f"t{t}.md").write_text("\n".join([MARK,f"# T{t}","",*ls,""]))
    if R.random()<.2: (A/"t9.md").write_text("my own file\n");(B/"t9.md").write_text(f"{MARK}\n# T9\n\n- fact 99x (2026-11, told by user)\n")
    e={"PATH":os.environ["PATH"],"HOME":str(h),"CLAUDE_PLUGIN_ROOT":P,"SELF_IMPROVE_TODAY":"2026-12-08","LANG":"en_US.UTF-8"}
    def si(*a,inp=""): r=subprocess.run(["bash",P+"/hooks/si.sh",*a],cwd=h/"proj",env=e,input=inp.encode(),capture_output=True);return r.stdout.decode()+("STDERR "+r.stderr.decode() if r.stderr else "")
    def where(): return {d:{f.stem for f in p.glob("t*.md")} for d,p in (("a",A),("b",B))}
    def snap():
        s=set()
        for d in(A,B):
            for f in d.glob("t*.md"): s|={(f.stem,l) for l in f.read_text().split("\n") if l.strip() and l!=MARK and not l.startswith("# ")}
        return s
    out=[]
    for step in range(5):
        b,w=snap(),where();facts=[(t,l) for t,l in b if l.startswith("- ") and "2026" in l];op=R.choice(["add","replace","remove","undo"]);t,l=R.choice(sorted(facts)) if facts else ("t0","");key=" ".join(l.split()[1:4]);n+=1
        if op=="add": o=si("note",t,inp=f"fresh {n}y")
        elif op=="replace": o=si("note",t,"--replace",key,inp=f"fresh {n}y")
        elif op=="remove": o=si("note",t,"--remove",key)
        else: o=si("undo")
        a,w2=snap(),where();gone,came=b-a,a-b
        if "STDERR" in o: out.append(("stderr",op,o[-300:]))
        elif op=="add" and (gone or len(came)!=1): out.append(("add",o[-300:],gone,came))
        elif op in("replace","remove") and ("Saved" in o or "Removed" in o) and (gone!={(t,l)} or len(came)!=(op=="replace")): out.append((op,o[-300:],(t,l),gone,came))
        elif op!="undo" and not("Saved" in o or "Removed" in o) and (gone or came): out.append((op+" refused but changed",o[-300:],gone,came))
        elif op=="undo" and len(gone)+len(came)>2: out.append(("undo",o[-300:],gone,came))
        moved=(w["a"]-w2["a"])&w2["b"]
        if op in("add","replace"):
            for m in moved:
                if f"Moved: {m}.md" not in o: out.append(("moved without a word",m,bud,o[-200:]))
        if w2["a"]&w2["b"]-{"t9"} and op!="undo": out.append(("still in both",w2))
    shutil.rmtree(h);return out
with ThreadPoolExecutor(4) as ex: rs=[x for r in ex.map(world,range(N)) for x in r]
c=collections.Counter(r[0] for r in rs);print(ver,N,"worlds, 5 commands each:",dict(c));seen=collections.Counter()
for r in rs:
    seen[r[0]]+=1
    if seen[r[0]]<=2: print("--",*r,sep="\n   ")
