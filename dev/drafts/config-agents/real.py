"""The first repo note beside an AGENTS.md, in the real Claude Code with a stand-in server: what is loaded before and after it. p: join without the repair, q: with it."""
import sys,os
from pathlib import Path
M=Path(__file__).resolve().parent; there=M/"run/dev/drafts/worktree-agents/probe.py"; sys.argv[1:]=[str(M/x/"plugin") for x in "ppq"]; __file__=str(there)
exec(compile(there.read_text().split("\njobs = [")[0],str(there),"exec"))
ARMS={"p":M/"p/plugin","q":M/"q/plugin"}
class B(World):
    def __init__(s,name,arm,conf,repo,files,links):
        s.arm,s.shell,s.name,s.marks,s.n=arm,"bash",name,[],0; s.t=top/name; s.h=s.t/"home"; s.main=s.h/repo; s.main.mkdir(parents=True,exist_ok=True); (s.h/".claude").mkdir(exist_ok=True); s.conf=conf.replace("~",str(s.h)) if conf else ""
        if conf=="~/linked": (s.h/"linked").symlink_to(s.h/".claude")
        real=(s.main/s.conf if s.conf and not s.conf.startswith("/") else Path(s.conf)) if s.conf else s.h/".claude"; real.mkdir(parents=True,exist_ok=True); (real/"self-improve").mkdir(exist_ok=True); (real/"rules").mkdir(exist_ok=True); (real/"self-improve/settings.md").write_text("mode: auto\nsecret_guard: on\n")
        for f,m in files.items(): s.marks.append(m) if m not in s.marks else 0; f=s.h/f; f.parent.mkdir(parents=True,exist_ok=True); f.write_text(f"- {m} is a rule\n")
        for a,b,how in links: (s.h/a).parent.mkdir(parents=True,exist_ok=True); (s.h/a).symlink_to(s.h/b) if how=="sym" else os.link(s.h/b,s.h/a)
        s.git("init","-q")
    def env(s): return {**super().env(),**({"CLAUDE_CONFIG_DIR":s.conf} if s.conf else {})}
AG,ME={"proj/AGENTS.md":"TEAM-MARK"},{".claude/CLAUDE.md":"MINE-MARK"}
L={"~/.claude/CLAUDE.md, repo in ~":("proj",{**AG,**ME},[]),"the home folder is the repo":(".",{"AGENTS.md":"TEAM-MARK",**ME},[]),"repo's CLAUDE.md is a link to mine":("proj",{**AG,**ME},[("proj/CLAUDE.md",".claude/CLAUDE.md","sym")]),"mine is a link to the repo's CLAUDE.md":("proj",{**AG,"proj/CLAUDE.md":"MINE-MARK"},[(".claude/CLAUDE.md","proj/CLAUDE.md","sym")]),
 "the two are one file, hard link":("proj",{**AG,**ME},[("proj/CLAUDE.md",".claude/CLAUDE.md","hard")]),"repo's .claude/CLAUDE.md is a link to mine":("proj",{**AG,**ME},[("proj/.claude/CLAUDE.md",".claude/CLAUDE.md","sym")]),"~/CLAUDE.md too":("proj",{**AG,**ME,"CLAUDE.md":"HOME-MARK"},[]),"repo with its own CLAUDE.md":("proj",{**AG,**ME,"proj/CLAUDE.md":"REPO-MARK"},[]),"no CLAUDE.md anywhere":("proj",AG,[]),"AGENTS.md in ~/.claude, repo there":(".claude",{".claude/AGENTS.md":"TEAM-MARK",**ME},[])}
CONF=["","~/work","~/.claude","~/.claude/","~/linked",".conf"]
def one(j):
    i,(n,(repo,files,links)),conf,arm=j
    try:
        w=B(f"{arm}{i}-{CONF.index(conf)}",arm,conf,repo,files,links); b=w.session(".")[0]; o=w.note("NOTE-MARK the deploy goes out on Monday","."); a,note=w.session("."); f=w.main/"CLAUDE.local.md"; return n,conf,arm,b,a,note,f.read_text().startswith("@") if f.exists() else o[:90]
    except Exception as e: return n,conf,arm,None,None,None,repr(e)[:300]
s=lambda x:"+".join(sorted(m[:-5] for m in x)) or "nothing"
J=[(i,l,c,a) for i,l in enumerate(L.items()) for c in CONF for a in "pq"]; lost=same=0; R={}
with ThreadPoolExecutor(6) as ex:
    for n,c,a,b,z,note,o in ex.map(one,J):
        R[n,c,a]=(b,z,note,o); print(f"{a} {c or 'unset':10} {n:44} "+(f"before {s(b):16} after {s(z):16} note {note} import {o}"+("" if b<=z and note else "   <-- LOST")+("   <-- NEW" if z-b else "") if b is not None else f"ERROR {o}"),flush=True)
print("\nunset: p and q differ in",[n for n in L if R[n,"","p"]!=R[n,"","q"]]); print("where q and p differ:",[(n,c) for n in L for c in CONF if R[n,c,"p"]!=R[n,c,"q"]])
