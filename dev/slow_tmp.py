"""Where the time goes in the two hooks with a long input. Prints times only."""
import json,os,re,subprocess,sys,tempfile,time
from pathlib import Path
R=Path(sys.argv[1]).resolve(); assert (R/"hooks/si.sh").exists(); BASH=r"C:\Program Files\Git\bin\bash.exe" if os.name=="nt" else "/bin/bash"
def run(script,args,inp,trace=False):
    with tempfile.TemporaryDirectory() as d:
        e=dict(os.environ,HOME=Path(d).as_posix(),USERPROFILE=Path(d).as_posix(),PS4="+@${EPOCHREALTIME:-$SECONDS} L$LINENO ")
        t=time.time(); p=subprocess.run([BASH]+(["-x"] if trace else [])+[(R/"hooks"/script).as_posix(),*args],input=inp.encode(),capture_output=True,env=e,cwd=d); return time.time()-t,p
log=lambda n:("here is the log, what went wrong?\n"+'2026-12-09 12:00:01 ERROR "something" failed in module x, path C:\\Users\\x\n'*7000)[:n]
P=lambda n: json.dumps({"session_id":"s1","cwd":"C:/x","hook_event_name":"UserPromptSubmit","prompt":log(n)})
G=lambda n,u="password: <a1b2> ": json.dumps({"tool_name":"Write","tool_input":{"file_path":"/home/u/.claude/rules/a.md","content":(u*(n//len(u)+1))[:n]}})
for n in (1000,10000,20000,40000,100000,480000): print("prompt",n,round(run("si.sh",["prompt"],P(n))[0],2),flush=True)
for n in (1000,10000,50000,100000,384000): print("guard, passwords",n,round(run("secret-guard.sh",[],G(n))[0],2),"| plain",round(run("secret-guard.sh",[],G(n,"- a plain line about the gateway and its timeouts\n"))[0],2),flush=True)
for name,script,args,inp in (("prompt","si.sh",["prompt"],P(480000)),("guard","secret-guard.sh",[],G(384000))):
    s,p=run(script,args,inp,True); last=None; gaps={}
    for m in re.finditer(rb"^\++@([\d.,]+) L(\d+) (.{0,70})",p.stderr,re.M):
        t=float(m[1].replace(b",",b"."))
        if last: g=gaps.setdefault(last[1],[0,0,last[2]]); g[0]+=t-last[0]; g[1]+=1
        last=(t,int(m[2]),m[3].decode("utf8","replace"))
    print("==",name,"traced",round(s,1),"s; the slowest lines:")
    for l,(g,c,x) in sorted(gaps.items(),key=lambda k:-k[1][0])[:9]: print(f"  line {l}: {g:.2f} s in {c} | {x!r}")
