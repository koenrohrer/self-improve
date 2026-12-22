"""Six sessions write ten notes each into one file while the machine is overloaded. Is every reply true? python3 writers.py PLUGIN LOAD"""
import json,os,subprocess,sys,tempfile,threading,time
from collections import Counter
from pathlib import Path
B=r"C:\Program Files\Git\bin\bash.exe" if os.name=="nt" else "/bin/bash"; P=Path(sys.argv[1]).resolve(); load=int(sys.argv[2]); C=Counter(); odd=[]; slow=[]
busy=[subprocess.Popen([sys.executable,"-c","while True: pass"]) for _ in range(load)]
try:
    for r in range(int(os.environ.get("ROUNDS","2"))):
        with tempfile.TemporaryDirectory() as d:
            h=Path(d); (h/"proj").mkdir(); (h/".claude/rules").mkdir(parents=True); e={**os.environ,"HOME":d,"USERPROFILE":d,"CLAUDE_PLUGIN_ROOT":P.as_posix()}; said={}
            def one(w):
                for i in range(10):
                    f=f"writer {w} fact {i} holds for the gateway"; t=time.time(); q=subprocess.run([B,(P/"hooks/si.sh").as_posix(),"note","gateway","--ok"],input=(f+"\n").encode(),capture_output=True,cwd=h/"proj",env=e); slow.append(time.time()-t); said[f]=(q.returncode,q.stdout.decode(errors="replace"),q.stderr.decode(errors="replace"))
            T=[threading.Thread(target=one,args=(w,)) for w in range(6)]; [t.start() for t in T]; [t.join() for t in T]
            A=[x for x in (h/".claude").rglob("*.md") if x.name!="log.md"]; text="\n".join(x.read_text(encoding="utf-8") for x in A if x.name=="gateway.md"); C["in "+", ".join(sorted(x.relative_to(h).as_posix() for x in A if "gateway" in x.name))]+=1
            for f,(c,o,x) in said.items():
                k="Saved" if o.startswith("Saved:") else "lock busy" if "another session" in o else "other"; there=text.count(f+" ("); C[f"{k}, {there} times in the file"]+=1
                if k=="other" or (k=="Saved")!=(there==1): odd.append([c,o[:160],x[:200]])
finally: [b.kill() for b in busy]
print("PASTE "+json.dumps({"load":load,**C,"longest call s":round(max(slow),1),"odd":odd[:4]}))
