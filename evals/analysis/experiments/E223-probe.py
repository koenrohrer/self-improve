"""Experiment 223: a long paste is taken out of the input without a look at its middle. python3 E223-probe.py <plugin of r> <plugin of v>, with SEED, from the top of the repo. Made-up inputs; prints counts and times only."""
import json,os,random,re,shutil,statistics,subprocess,sys,tempfile,time
from pathlib import Path
if os.name!="nt" and not os.environ.get("LC_ALL"): os.environ["LANG"]=os.environ.get("LANG") or "en_US.UTF-8"
B=r"C:\Program Files\Git\bin\bash.exe" if os.name=="nt" else "/bin/bash"; rnd=random.Random(int(os.environ.get("SEED","1"))); n=ok=fast=0; ODD=[]
def body(a): t=Path(a,"hooks/lib/prompt.sh").read_text(encoding="utf-8"); i=t.index("  jfield cwd; cwd="); j=t.index("  # The text still has its JSON escapes"); return re.search(r"^long_prompt\(\) *\{.*?^\}\n",Path(a,"hooks/si.sh").read_text(encoding="utf-8"),re.S|re.M).group(0),t[i:j]
core=Path(sys.argv[1],"hooks/si.sh").read_text(encoding="utf-8"); need="\n".join(re.search(rf"^{k}\(\) *\{{.*?^\}}",core,re.S|re.M).group(0) for k in ("read_input","jfield"))
W=["log","\"x\"","C:\\Users\\y","größe","\\\\","\"","done.\n","a\tb","\\\"","},{","\",\"prompt\":\"z","—"]
with tempfile.TemporaryDirectory() as d:
    f,b=body(sys.argv[2])
    for a in ("r","v"):      # the plain way and the new one, both of v: the request must come out the same
        Path(d,a).write_bytes((need+"\n"+(f if a=="v" else "long_prompt() { return 1; }")+"\nmain() { local cwd prompt; read_input\n"+b+"\nprintf '%s|%s' \"$cwd\" \"$prompt\"; }\nmain\n").encode())
    f,_=body(sys.argv[2]); Path(d,"way").write_bytes((need+"\n"+f+"\npart=16000; [[ $OSTYPE == msys* || $OSTYPE == cygwin* ]] && part=6000; read_input; long_prompt && printf new\n").encode())
    for i in range(int(os.environ.get("N","48"))):
        size=[30000,60000,95000,101000,120000,300000][i//2%6]; w=[]; s=0
        while s<size: x=rnd.choice(W) if rnd.random()<.3 else "".join(rnd.choice("abcdefgh0123") for _ in range(rnd.randint(1,9))); w.append(x); s+=len(x)+1
        p=(" " if i%6 else "").join(w); q={"session_id":"s","cwd":"/x/y z"}; 
        if i%4==3: q={"session_id":"s","prompt":p,"cwd":"/x"}
        else: q["prompt"]=p
        if i%3==0: q.update({"permission_mode":"default","note":"w "*[1,50,13000,30000][i//3%4]})
        inp=json.dumps(q,ensure_ascii=bool(i%2),separators=((",",":") if i%5 else (", ",": "))).encode(); o=[subprocess.run([B,Path(d,a).as_posix()],input=inp,capture_output=True) for a in ("r","v")]
        n+=1; good=o[0].stdout==o[1].stdout and o[0].stdout; ok+=bool(good)
        q2=subprocess.run([B,Path(d,"way").as_posix()],input=inp,capture_output=True).stdout; fast+=q2==b"new"
        if not good: ODD.append([i,size,len(o[0].stdout),len(o[1].stdout)])
print(json.dumps({"part":"taken out","inputs":n,"same":ok,"by the new way":fast,"first differences":ODD[:3]}),flush=True)
# 2. the whole hook, on requests of every length: the same answer, the same files
MSG=[x["text"] for x in json.loads(Path("evals/analysis/data/batch2.json").read_text(encoding="utf-8"))]; LOG='2026-12-09 12:00:01 ERROR "something" failed in module x, path C:\\Users\\x\n'; A={"r":Path(sys.argv[1]).resolve(),"v":Path(sys.argv[2]).resolve()}
with tempfile.TemporaryDirectory(ignore_cleanup_errors=True) if sys.version_info>=(3,10) else tempfile.TemporaryDirectory() as d:
    D=Path(d).resolve(); same=files=0; T={a:{"500 KB":[],"short":[]} for a in A}; todo=[]
    for i in range(40):
        a,b=rnd.choice(MSG),rnd.choice(MSG); k=i%4; b="by the way we always squash-merge" if k==1 else b; mid=LOG*(0 if k==0 else [0,1500,4000,7000][k]); todo.append((f"s{i%5}",a if k==0 else a+"\n"+mid+b,i%8==3))
    def home(a):
        for x in ("home","p"): shutil.rmtree(D/x,ignore_errors=True)
        shutil.copytree(A[a],D/"p"); h=D/"home"; (h/".claude/self-improve").mkdir(parents=True); (h/"proj").mkdir(); (h/".claude/self-improve/settings.md").write_text("- fact_cues: wide\n"); return h
    def call(h,mode,q): return subprocess.run([B,(D/"p/hooks/si.sh").as_posix(),mode],input=json.dumps(q).encode(),capture_output=True,cwd=h/"proj",env={**os.environ,"HOME":str(h),"USERPROFILE":str(h),"CLAUDE_PLUGIN_ROOT":(D/"p").as_posix(),"SELF_IMPROVE_TODAY":"2026-12-08"})
    seen={}
    for a in A:
        h=home(a); call(h,"session-start",{"session_id":"s0","cwd":str(h/"proj"),"source":"startup"}); seen[a]=[]
        for s,p,more in todo:
            q={"session_id":s,"cwd":str(h/"proj"),"prompt":p}; q.update({"permission_mode":"default"} if more else {}); o=call(h,"prompt",q); seen[a].append((o.returncode,o.stdout,o.stderr,sorted(str(f.relative_to(h)) for f in h.rglob("*") if f.is_file())))
    said=sum(bool(x[1].strip()) for x in seen["v"])
    print(json.dumps({"part":"whole hook","requests":len(todo),"same answer":sum(x[:3]==y[:3] for x,y in zip(seen["r"],seen["v"])),"same files":sum(x[3]==y[3] for x,y in zip(seen["r"],seen["v"])),"with an answer":said,"exit 0 without an error":sum(x[0]==0 and not x[2] for x in seen["v"])}),flush=True)
    for a in A: shutil.copytree(A[a],D/("p"+a)); 
    for i in range(int(os.environ.get("TURNS","15"))):
        for a in (list(A) if i%2 else list(A)[::-1]):
            shutil.rmtree(D/"p",ignore_errors=True); shutil.copytree(D/("p"+a),D/"p"); h=D/"home"
            for name,p in (("short","what does this do"),("500 KB","here is the log, what went wrong?\n"+LOG*6000)):
                t=time.perf_counter(); o=call(h,"prompt",{"session_id":f"t{i}","cwd":str(h/"proj"),"prompt":p}); T[a][name].append(1000*(time.perf_counter()-t)); assert o.returncode==0
print(json.dumps({"part":"ms",**{n:{a:{"median":round(statistics.median(T[a][n])),"max":round(max(T[a][n]))} for a in A} for n in ("short","500 KB")}}),flush=True)
