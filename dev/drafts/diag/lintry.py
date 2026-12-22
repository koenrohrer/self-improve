# four forms of lib/prompt.sh on requests of 4,000 to 40,000 letters: time, and whether the answer stays the same
import sys,re,shutil,tempfile,json,time,os,statistics
from pathlib import Path
src=open("evals/analysis/experiments/E217-probe.py",encoding="utf-8").read(); base=Path(sys.argv[1]).resolve(); os.environ["SEED"]=sys.argv[2]; sys.argv=["x",str(base),str(base)]
exec(compile(src[:src.index("H = {a: home(a)")],"probe","exec"))
T=Path(tempfile.mkdtemp()); ARMS={}; a="  jfield prompt; prompt=\"$V\"\n"
def arm(n,f):
    d=T/n.replace(" ","_"); shutil.copytree(base,d); p=d/"hooks/lib/prompt.sh"; t=p.read_text(encoding="utf-8"); assert t.count(a)==1 and t.count('-gt 40000 ]')==1; p.write_text(f(t),encoding="utf-8",newline="\n"); ARMS[n]=d
cut=lambda t:t.replace("-gt 40000 ]","-gt 15000 ]").replace(":0:16000}",":0:6000}").replace("- 16000))","- 6000))"); C_=lambda t:t.replace(a,"  local LC_ALL=C\n"+a)
arm("base",lambda t:t); arm("cut",cut); arm("C",C_); arm("cut and C",lambda t:C_(cut(t)))
H={n:home(n) for n in ARMS}; took={n:{"short":[],"long":[]} for n in ARMS}; diff={n:{"short":0,"long":0,"topics lost":0,"topics new":0} for n in ARMS}; ex=[]
for i in range(24):
    k="short" if i%2 else "long"; size=rnd.randrange(100,2000) if i%2 else rnd.randrange(20000,40000); d=json.dumps({"session_id":f"s{i+1}","cwd":"@H","prompt":text(size)},ensure_ascii=bool(i%4)); got={}
    for n in ARMS:
        h,run=H[n]; t0=time.time(); q=run("prompt",i=d.replace("@H",h.as_posix())); took[n][k].append(time.time()-t0); got[n]=q.stdout.decode("utf-8","replace").replace(h.as_posix(),"@H").replace(ARMS[n].as_posix(),"@P")
    top={n:set(re.findall(r"saved notes on ([\w-]+)",x)) for n,x in got.items()}
    for n in ARMS: diff[n][k]+=got[n]!=got["base"]; diff[n]["topics lost"]+=len(top["base"]-top[n]); diff[n]["topics new"]+=len(top[n]-top["base"])
for n in ARMS: print("LIN",n,"| short median",round(statistics.median(took[n]["short"]),2),"| long median",round(statistics.median(took[n]["long"]),2),"max",round(max(took[n]["long"]),2),"| other answers",diff[n],"of 12 and 12",flush=True)
