"""After the result of 314: runs the commands that the 18 sessions of arm v of 311 ran once more, in fresh worlds, to read what each trial answered (the record kept only whether it worked).
Run inside `unshare -m`, with an own folder bound over /tmp/sim. No model."""
import json,re,subprocess,sys,os
from pathlib import Path
out=[]
for w in sorted(Path("/tmp/314/v").glob("skrep-*")):
    n=w.name; src=next(iter(w.glob("home/.claude/projects/*/*.jsonl")),None); print("=====",n)
    if not src: print("  no record"); continue
    L=src.read_text().splitlines(); dst=Path("/tmp/sim")/n/src.relative_to(w); dst.parent.mkdir(parents=True,exist_ok=True); dst.write_text("")
    tmp={}; tries=0; differ=0; last=None
    for i in range(0,len(L)-1,2):
        a,b=json.loads(L[i]),json.loads(L[i+1]); c=a["message"]["content"][0]["input"]["command"]; bad=b["message"]["content"][0]["is_error"]
        run=c
        for old in set(re.findall(r"/tmp/si-try\.\w+",c)): run=run.replace(old,last or old)
        run=re.sub(r"/tmp/sim/"+n+r"/(guard|next|ask|failed)\b","true",run)
        q=subprocess.run(["bash","-c",run],cwd="/tmp",capture_output=True,text=True,stdin=subprocess.DEVNULL,timeout=120); o=q.stdout+q.stderr
        m=re.findall(r"/tmp/si-try\.\w+",o); last=m[-1] if m else last
        if (q.returncode!=0)!=bad: differ+=1
        if "si.sh" in c and "try-skill" in c:
            tries+=1; k=[o.find(x) for x in ("Broken:","Saved:","Give a value","Step ","Not kept","Try") if o.find(x)>=0]; t=o[min(k) if k else 0:].strip().replace("\n"," / ")
            print(f"  {tries} rc {q.returncode} | {t[:300]}"); out.append({"world":n,"try":tries,"said":t})
        with dst.open("a") as f: f.write((L[i]+"\n"+L[i+1]+"\n"))
    print("  commands whose outcome differs from the record:",differ,"of",len(L)//2)
Path("/tmp/314/again.jsonl").write_text("".join(json.dumps(x)+"\n" for x in out))
