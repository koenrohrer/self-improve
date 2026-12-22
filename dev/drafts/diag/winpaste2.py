# how long a request of 40 and of 500 KB takes with 0.2.128, with 218's change, and with 218 and the direct cut of 223 (16,000 letters from each end)
import sys,os,json,re,shutil,subprocess,tempfile,time,statistics
from pathlib import Path
B=Path(sys.argv[1]).resolve(); X=Path(sys.argv[2]).resolve(); T=Path(tempfile.mkdtemp()); BASH=r"C:\Program Files\Git\bin\bash.exe" if os.name=="nt" else "/bin/bash"; A={}
def arm(n,*vs):
    d=T/n; shutil.copytree(B,d); [subprocess.run([sys.executable,str(X/v),str(d)],check=True) for v in vs]; A[n]=d
arm("r"); arm("218","x218/variant.py"); arm("218+cut","x218/variant.py","cut223.py")
line="2026-12-21 10:02:11 INFO step nine \"passed\" see staging/run-42 {ok} C:\\tmp\\a — naïve\n"
for size in (300,40000,120000,500000):
    p="please look at this log:\n"+(line*(size//len(line)+1))[:size]+"\nfrom now on use pnpm here"; took={a:[] for a in A}; out={}
    for i in range(7):
        for a,d in A.items():
            h=T/f"h{a}"; h.mkdir(exist_ok=True); t0=time.time(); q=subprocess.run([BASH,(d/"hooks/si.sh").as_posix(),"prompt"],input=json.dumps({"session_id":f"s{size}{i}","cwd":h.as_posix(),"prompt":p}).encode(),capture_output=True,env={**os.environ,"HOME":h.as_posix(),"USERPROFILE":str(h),"CLAUDE_PLUGIN_ROOT":str(d)}); took[a].append(time.time()-t0); out[a]=q.stdout.replace(d.as_posix().encode(),b"P").replace(h.as_posix().encode(),b"H")
    print("PASTE",size,{a:[round(statistics.median(x),2),round(max(x),2)] for a,x in took.items()},"same answer",len(set(out.values()))==1,len(out["r"]),flush=True)
