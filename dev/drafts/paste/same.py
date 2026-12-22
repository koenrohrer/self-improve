"""Is the request that the hook works with the same, byte for byte, with r and v? The two ways of taking it out of the input, on made-up long inputs."""
import json,os,random,re,subprocess,sys,tempfile
from pathlib import Path
B=r"C:\Program Files\Git\bin\bash.exe" if os.name=="nt" else "/bin/bash"; rnd=random.Random(int(os.environ.get("SEED","1"))); n=ok=fast=0
def body(a): t=Path(a,"hooks/lib/prompt.sh").read_text(encoding="utf-8"); i=t.index("  jfield cwd; cwd="); j=t.index("  # The text still has its JSON escapes"); f=t[t.index("long_prompt() {"):t.index("mode_prompt() {")] if "long_prompt() {" in t else ""; return f,t[i:j]
core=Path(sys.argv[1],"hooks/si.sh").read_text(encoding="utf-8"); need="\n".join(re.search(rf"^{k}\(\) *\{{.*?^\}}",core,re.S|re.M).group(0) for k in ("read_input","jfield"))
W=["log","\"x\"","C:\\Users\\y","größe","\\\\","\"","done.\n","a\tb","\\\"","},{","\",\"prompt\":\"z","—"]
with tempfile.TemporaryDirectory() as d:
    for a in ("r","v"):
        f,b=body(sys.argv[1 if a=="r" else 2]); Path(d,a).write_bytes((need+"\n"+f+"\nmain() { local cwd prompt; read_input\n"+b+"\nprintf '%s|%s' \"$cwd\" \"$prompt\"; }\nmain\n").encode())
    for i in range(int(os.environ.get("N","24"))):
        size=rnd.choice([30000,60000,95000,101000,120000,300000]); w=[]; s=0
        while s<size: x=rnd.choice(W) if rnd.random()<.3 else "".join(rnd.choice("abcdefgh0123") for _ in range(rnd.randint(1,9))); w.append(x); s+=len(x)+1
        p=(" " if i%6 else "").join(w); q={"session_id":"s","cwd":"/x/y z"}; 
        if i%4==3: q={"session_id":"s","prompt":p,"cwd":"/x"}
        else: q["prompt"]=p
        if i%3==0: q.update({"permission_mode":"default","note":"w "*rnd.choice([1,50,13000,30000])})
        inp=json.dumps(q,ensure_ascii=bool(i%2),separators=((",",":") if i%5 else (", ",": "))).encode(); o=[subprocess.run([B,Path(d,a).as_posix()],input=inp,capture_output=True) for a in ("r","v")]
        n+=1; good=o[0].stdout==o[1].stdout and o[0].stdout; ok+=bool(good)
        if not good: print("DIFF",i,size,len(o[0].stdout),len(o[1].stdout),o[1].stderr[:200])
print("SAME "+json.dumps({"inputs":n,"same":ok}))
