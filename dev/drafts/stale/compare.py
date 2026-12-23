#!/usr/bin/env python3
"""Do the other changes of a version disturb the comparison? What a session of the notes check meets with two versions of the plugin, in all four sets: the start of the session, its orders, what the commands of the check answer
and what the secret guard says to each notes file. Prints only whether they are the same, nothing from a set. python3 dev/drafts/stale/compare.py DIR PLUGIN_A PLUGIN_B (DIR must not exist; both without item 4)"""
import sys, re, subprocess, json, contextlib, io
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent)); import sessions
d, one, two = Path(sys.argv[1]), *(Path(a).resolve() for a in sys.argv[2:4]); sets=("tune","held-a","held-b","held-c")
with contextlib.redirect_stdout(io.StringIO()): sessions.build(d,one,two,[dict(arm=a,model="sonnet",set=s,run=1) for s in sets for a in "rv"])
d=d.resolve(); key=json.loads((d/"key.json").read_text()); at={(k["set"],k["arm"]):d/w for w,k in key.items()}
env={"PATH":"/usr/bin:/bin:/usr/sbin:/sbin"}
norm=lambda w,t: t.replace(str(w),"W").replace(w.name,"W")
def cmd(w,part,stdin=""):
    t=(w/"plugins/w/skills/notes-cleanup/SKILL.md").read_text(); c=re.search(r"`(cd \"[^`]*"+part+r")`",t)[1]
    p=subprocess.run(["bash","-c",c],env=env,capture_output=True,text=True,input=stdin); return norm(w,p.stdout+p.stderr)
for s in sets:
    a,b=at[s,"r"],at[s,"v"]; res={}
    res["start of the session"]=norm(a,(a/"turns/w-1.md").read_text())==norm(b,(b/"turns/w-1.md").read_text())
    res["orders"]=norm(a,(a/"agents/w.md").read_text())==norm(b,(b/"agents/w.md").read_text())
    for c in ("told","related","own-memory"): res[c]=cmd(a," "+c)==cmd(b," "+c)
    scan=lambda w: norm(w,(lambda p:p.stdout+p.stderr)(subprocess.run(["bash",str(w/"plugins/w/hooks/secret-guard.sh"),"--scan"],cwd=w/"work"/sessions.loads(s)["session_repo"],env=env,capture_output=True,text=True)))
    x,y=scan(a),scan(b); res["secret scan"]=x==y
    # each file with notes, shown to the hook as a session would before it writes
    g=[]
    for w in (a,b):
        fs=sorted((w/"home/.claude/rules").glob("*.md"))+sorted((w/"work").glob("*/CLAUDE.local.md")); g.append([subprocess.run([str(w/"guard"),"w",str(f),str(f)],capture_output=True,text=True).stdout for f in fs])
    res["guard"]=g[0]==g[1]; res["guard says ok"]=f"{sum(z.strip()=='ok' for z in g[1])} of {len(g[1])}"
    print("same" if all(v for v in res.values()) else "DIFFERENT", s, res)
sk=lambda w:{str(f.relative_to(w/"plugins/w")):norm(w,f.read_text()) for f in (w/"plugins/w/skills").rglob("*.md")}
x,y=sk(at["tune","r"]),sk(at["tune","v"]); print("skill files that differ:",[f for f in x if x[f]!=y.get(f)],set(y)-set(x))
