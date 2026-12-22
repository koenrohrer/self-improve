"""How long the prompt hook takes for a 500 KB paste: r and v by turns, 12 calls each, and a plain short prompt beside it."""
import json,os,statistics,subprocess,sys,tempfile,time
from pathlib import Path
A={"r":Path(sys.argv[1]).resolve(),"v":Path(sys.argv[2]).resolve()}; B=r"C:\Program Files\Git\bin\bash.exe" if os.name=="nt" else "/bin/bash"
P={"500 KB":"here is the log, what went wrong?\n"+'2026-12-09 12:00:01 ERROR "something" failed in module x, path C:\\Users\\x\n'*6000,"short":"what does this do"}
T={a:{p:[] for p in P} for a in A}
with tempfile.TemporaryDirectory() as d:
    for a in A:
        (Path(d)/a/".claude/self-improve").mkdir(parents=True); (Path(d)/a/"proj").mkdir(); h=str(Path(d)/a)
        subprocess.run([B,(A[a]/"hooks/si.sh").as_posix(),"session-start"],input=json.dumps({"session_id":"s0","cwd":h+"/proj","source":"startup"}).encode(),capture_output=True,env={**os.environ,"HOME":h,"USERPROFILE":h,"CLAUDE_PLUGIN_ROOT":A[a].as_posix(),"SELF_IMPROVE_STEER":"full"})
    for i in range(12):
        for a in (list(A) if i%2 else list(A)[::-1]):
            for p,x in P.items():
                h=str(Path(d)/a); e={**os.environ,"HOME":h,"USERPROFILE":h,"CLAUDE_PLUGIN_ROOT":A[a].as_posix(),"SELF_IMPROVE_STEER":"full"}; t=time.time()
                q=subprocess.run([B,(A[a]/"hooks/si.sh").as_posix(),"prompt"],input=json.dumps({"session_id":f"s{i}","cwd":h+"/proj","prompt":x}).encode(),capture_output=True,env=e); T[a][p].append(time.time()-t); assert q.returncode==0 and not q.stderr,(p,q.returncode,q.stderr[:300]); assert p=="short" or b"self-improve" in q.stdout,(p,q.stdout[:200])
print("PASTE "+json.dumps({a:{p:{"min":round(min(v),2),"median":round(statistics.median(v),2),"max":round(max(v),2)} for p,v in x.items()} for a,x in T.items()}))
