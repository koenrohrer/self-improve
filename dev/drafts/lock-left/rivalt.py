"""rival.py PLUGIN N [group] [page-refresh|note|undo|checked|sync]: is another program's lock deleted when the Stop hook, or another command that takes the lock, is ended while it gives its own lock back? Made-up homes, no session, no model; Linux and macOS.
N times the hook is ended right after its lock file has gone, and N times around that moment. A rival waits and takes the lock as soon as it is free. `group`: the signal goes to the hook's whole process group."""
import collections,json,os,random,shutil,signal,subprocess,sys,tempfile,threading,time
from pathlib import Path
SI=str(Path(sys.argv[1]).resolve()/"hooks/si.sh"); N=int(sys.argv[2]); GROUP="group" in sys.argv[3:]; WHAT=([x for x in sys.argv[3:] if x!="group"] or ["page-refresh"])[0]; R=random.Random(356); 
DO={"page-refresh":(["page-refresh"],json.dumps({"session_id":"s-1","cwd":"."})),"note":(["note","jira"],"The project key is OPS"),"undo":(["undo"],""),"checked":(["checked","."],"- The gateway listens on 8787 (2026-12, told by user)"),"sync":(["sync","now"],"")}[WHAT]
def ino(L):
    try: return os.stat(L).st_ino
    except FileNotFoundError: return None
def start():
    h=Path(tempfile.mkdtemp(prefix="rv-")); (h/"proj").mkdir(); subprocess.run(["git","init","-q",str(h/"proj")]); e={"PATH":os.environ["PATH"],"HOME":str(h),"LANG":"C.UTF-8","CLAUDE_PLUGIN_ROOT":str(Path(SI).parent.parent)}
    for n,t in (("portkey","The gateway listens on 8787"),("grafana","Boards live in ops")): subprocess.run(["bash",SI,"note",n],input=t.encode(),env=e,cwd=h/"proj",capture_output=True)
    if WHAT=="sync": (h/"share").mkdir(); subprocess.run(["bash",SI,"sync","on",str(h/"share")],env=e,cwd=h/"proj",capture_output=True)
    p=subprocess.Popen(["bash",SI,*DO[0]],stdin=subprocess.PIPE,stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL,env=e,cwd=h/"proj",start_new_session=True); p.stdin.write(DO[1].encode()); p.stdin.close()
    return h,str(h/".claude/self-improve/note.lock"),p
def first(L,p):      # waits until the hook holds its lock
    end=time.time()+15
    while time.time()<end and p.poll() is None:
        if ino(L): return ino(L)
def once(after):
    h,L,p=start(); mine=first(L,p); got=None
    if not mine: return "never held"
    SH=[]
    def shoot():
        SH.append(time.time())
        try: (os.killpg if GROUP else os.kill)(p.pid,signal.SIGTERM)
        except (ProcessLookupError,PermissionError): pass
    if after is not None: threading.Timer(after,shoot).start()
    while got is None:
        try: f=os.open(L,os.O_CREAT|os.O_EXCL|os.O_WRONLY); got=os.fstat(f).st_ino; T0=time.time(); os.close(f)
        except FileExistsError:
            if p.poll() is not None: time.sleep(.3)
            if p.poll() is not None and ino(L)==mine: shutil.rmtree(h,ignore_errors=True); return "own lock left"
    if after is None: shoot()
    p.wait(); time.sleep(.03); o="fine" if ino(L)==got else "RIVAL'S LOCK DELETED"
    if o!="fine": print("after",after,"rc",p.returncode,"rival at",T0,"shot at",SH,"mine",mine,"got",got,"now",ino(L)); print((h/"tr").read_text())
    shutil.rmtree(h,ignore_errors=True); return o
def held():
    h,L,p=start(); first(L,p); a=time.time()
    while ino(L): pass
    b=time.time()-a; p.wait(); shutil.rmtree(h,ignore_errors=True); return b
H=sorted(held() for _ in range(9))[4]; a=collections.Counter(once(None) for _ in range(3)); b=collections.Counter(once(max(0,H+R.uniform(-.012,.004))) for _ in range(N))
print(f"{WHAT}{' group'*GROUP}: held about {H*1000:.0f} ms | right after: {dict(a)} | around: {dict(b)}"); sys.exit(bool(a["RIVAL'S LOCK DELETED"]+b["RIVAL'S LOCK DELETED"]))
