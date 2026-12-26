#!/usr/bin/env python3
"""355, its second part: does the first note, or the added line, take rules from any worktree or folder that had them, more than without the change? trees.py <plugin b> <plugin v>, the real Claude Code from PATH, a stand-in server, made-up homes.
Sessions in the main folder, two worktrees in .claude/worktrees, one in .worktrees, one beside the repo, and a subfolder of each; the note is taught in each of them. Both versions, before and after."""
import sys
from pathlib import Path
b,v=sys.argv[1:3]; sys.argv[1:]=[b,b,v]; there=Path(__file__).resolve().parents[1]/"worktree-agents/probe.py"
if not there.exists(): there=Path(__file__).resolve().parent/"run/dev/drafts/worktree-agents/probe.py"
__file__=str(there); exec(compile(there.read_text(encoding="utf-8").split("\njobs = [")[0],str(there),"exec"))
import collections
N=int(os.environ.get("WORLDS","60")); SH=SHELLS[int(os.environ.get("SHELL_I","0"))]; T={"main":".","x":X,"y":Y,"z":".worktrees/z","out":"../out"}; PL={**T,**{k+"/p":p+"/p" for k,p in T.items()}}; KINDS={"-":({},{},{},None)}
class R(World):
    def __init__(s,name,arm):
        super().__init__(name,"-",arm,SH); s.git("worktree","add","-q",Y); s.git("worktree","add","-q",".worktrees/z"); s.git("worktree","add","-q","../out"); s.marks=[]
        for p in PL.values(): (s.main/p).mkdir(parents=True,exist_ok=True)
    def put(s,f,text=None): g=s.main/f; g.parent.mkdir(parents=True,exist_ok=True); m=f"RULE<{f}>"; g.write_text(m+"\n" if text is None else text); text is None and s.marks.append(m)
def make(i,arm):
    r=random.Random(f"{SEED} t{i}"); w=R(f"t{i}{arm}",arm); made=[]
    for n,p in PL.items():
        if r.random()<(.6 if "/" not in n else .2): f=p+"/"+r.choice([A,A,D]); w.put(f); made.append(f)
        if r.random()<(.45 if n=="main" else .2 if "/" not in n else .08): f=p+"/"+r.choice([C,C,".claude/CLAUDE.md"]); w.put(f); made.append(f)
    if r.random()<.15: w.put("../AGENTS.md"); made.append("../AGENTS.md")
    for p in T.values(): subprocess.run(["git","add","-A","--",".",":!.claude/worktrees",":!.worktrees"],cwd=w.main/p,env=w.env(),capture_output=True)
    return w,made,r.choice(["main","x","x","x","y","z","out","x/p"])
def one(i):
    o={}
    for arm in "bv":
        w,made,at=make(i,arm)
        if arm=="b": before={n:w.session(p)[0] for n,p in PL.items()}
        said=w.note("NOTE-MARK the deploy goes out on Monday",PL[at]); after={n:w.session(p) for n,p in PL.items()}; o[arm]=(said,after,[n for n,p in T.items() if (w.main/p/"CLAUDE.local.md").exists()])
    return made,at,before,o
J=list(range(N)); more=[]; back=0; silent=[]; false=[]; wrongname=[]; new=[]; lostv=lostb=0; kinds=collections.Counter()
with ThreadPoolExecutor(6 if not NT else 4) as ex:
    for i,(made,at,bef,o) in zip(J,ex.map(one,J)):
        L={a:{n:sorted(bef[n]-o[a][1][n][0]) for n in PL if bef[n]-o[a][1][n][0]} for a in "bv"}; G={a:{n:sorted(o[a][1][n][0]-bef[n]) for n in PL if o[a][1][n][0]-bef[n]} for a in "bv"}
        lostb+=bool(L["b"]); lostv+=bool(L["v"]); worse={n:x for n,x in L["v"].items() if set(x)-set(L["b"].get(n,[]))}
        if worse: more.append((i,made,at,worse))
        if {n:x for n,x in L["b"].items() if set(x)-set(L["v"].get(n,[]))}: back+=1
        g={n:x for n,x in G["v"].items() if set(x)-set(G["b"].get(n,[]))}
        if g: new.append((i,made,at,g))
        s=[l for l in o["v"][0].splitlines() if "no longer loads" in l]
        if L["v"] and not s: silent.append((i,made,at,L["v"],o["v"][2]))
        if not L["v"] and s: false.append((i,made,at,s[0][:260]))
        if L["v"] and s and "Its first line" not in s[0]:
            named=[m for m in made if (m.replace("./","",1) if m.startswith("./") else m).replace("../","work/") in s[0]]
            if not any(f"RULE<{m}>" in sum(L["v"].values(),[]) for m in named): wrongname.append((i,made,at,L["v"],s[0][:200]))
        kinds[at]+=1
print(subprocess.run([EXE,"--version"],capture_output=True,text=True).stdout.strip(),SH,N,"repos, seed",SEED,"note taught in",dict(kinds)); print(f"a rule is lost somewhere: b in {lostb}, v in {lostv}; v gives some back in {back}")
for n,x in (("v takes a rule that b leaves",more),("v gives a rule that was not given before",new),("lost and nothing said",silent),("said and nothing lost",false),("names a file that is not lost",wrongname)): print(f"{n}: {len(x)}"); [print("    ",str(q)[:900]) for q in x[:4]]
BOTH=json.dumps({"pluginConfigs":{"cc-plugin-agents-md@builtin":{"options":{"instructionFiles":"claude-md-and-agents-md"}}}})
for f in ("home",".claude/settings.json",".claude/settings.local.json"):      # who set it for this repo alone: is it told of a loss that is none?
    w=R("set"+str(len(f)),"v"); w.put(A); w.put("p/"+A); (w.c/"settings.json" if f=="home" else w.main/f).parent.mkdir(parents=True,exist_ok=True); (w.c/"settings.json" if f=="home" else w.main/f).write_text(BOTH); bef=w.session("p")[0]; said=w.note("NOTE-MARK the deploy goes out on Monday","."); aft=w.session("p")[0]; print(f"the setting stands in {f}: a session in p had {len(bef)} rules and has {len(aft)}; the reply speaks of a loss: {'no longer loads' in said}")
shutil.rmtree(top,ignore_errors=True); sys.exit(bool(more))
