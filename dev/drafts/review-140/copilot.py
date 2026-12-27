"""Random patches as VS Code's Copilot sends them, to the plugin's real hook on Windows. A patch that brings a made-up key into a notes file has to be refused; one that brings none has to pass, unless a project file gets one in the same patch (known: judged as a whole).
copilot.py 5.1|7 SEED N"""
import sys,os,random,json,shutil,tempfile,collections
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor
RV=Path(os.environ["RV"]);sys.path.insert(0,str(RV/"new/dev"));os.environ["PLUGIN"]=str(RV/"new/plugin")
sh,seed,N=sys.argv[1],int(sys.argv[2]),int(sys.argv[3]);sys.argv=sys.argv[:1]
import test_copilot_windows as T
K=T.KEY;PW="- the password is Wh!ro-8Gt3Kx5nPq"
def one(i):
    R=random.Random(seed*1000+i);t=Path(tempfile.mkdtemp(prefix="rv ")).resolve();home=t/"home";proj=t/"proj";rules=home/".claude/rules";rules.mkdir(parents=True);(home/".claude/self-improve/notes").mkdir(parents=True);proj.mkdir()
    env=T.env_for(home,RV/"new/plugin");p=["*** Begin Patch"];bad=proj_key=False;kinds=[]
    for n in range(R.randint(1,3)):
        lead=R.choice(["",""," ","\t"]);sec=R.choice([K,K,PW]);eol=R.choice(["\n","\r\n"])
        note=R.choice([str(rules/f"n{n}.md"),(rules/f"n{n}.md").as_posix(),str(home/f".claude/self-improve/notes/n{n}.md"),f"..\\home\\.claude\\rules\\n{n}.md",str(rules/f"N{n}.MD").upper()])
        kind=R.choice(["move","move","move","add","update","projadd","held"]);kinds.append(kind)
        if kind in("move","held"):
            f=proj/f"s{n}.md";copies=R.choice([0,1,1,2]);cut=R.randint(0,copies) if copies else 0;where=R.choice(["note","note","proj"]);ls=["# S","- b"]+[sec]*copies+["- plain"];f.write_bytes(eol.join(ls).encode()+b"\n")
            src=R.choice([f.name,str(f),f.as_posix(),".\\"+f.name]);dst=note if where=="note" else f"d{n}.md"
            p+=[f"{lead}*** Update File: {src}",f"{lead}*** Move to: {dst}","@@"," # S","-- b","+- c"]+["-"+sec]*cut+(["+- in the vault"] if cut else [])
            if copies>cut and where=="note": bad=True
        elif kind=="add":
            k=R.random()<.4;p+=[f"{lead}*** Add File: {note}","+# N","+"+(sec if k else "- a fact")];bad|=k
        elif kind=="update":
            f=rules/f"n{n}.md";f.write_text("# N\n- b\n"+sec+"\n");k=R.random()<.4;p+=[f"{lead}*** Update File: {f}","@@"," # N"]+(["-- b","+"+sec] if k else ["-"+sec,"+- gone"]);bad|=k
        else: p+=[f"{lead}*** Add File: p{n}.md","+"+sec];proj_key=True
    text=R.choice(["\n","\r\n"]).join(p+["*** End Patch",""]);d=T.call("apply_patch",R.choice([text,{"input":text}]),proj)
    r=T.calm(T.hook,sh,T.GUARD,d,env);g=T.denied(r);shutil.rmtree(t,ignore_errors=True)
    v="right" if (g==2)==bad else "LET THROUGH" if bad else "refused, a project file has the key" if proj_key else "FALSE ALARM"
    return (v if g in(0,2) else "broken "+str(g)),kinds,text.replace(K[6:],"KEY"),r[2][:200]
with ThreadPoolExecutor(4) as ex: rs=list(ex.map(one,range(N)))
print(sh,"seed",seed,collections.Counter(r[0] for r in rs))
for r in [r for r in rs if r[0] not in("right",) and "project file" not in r[0]][:6]: print("--",*r,sep="\n")
# a file that another program has open for writing, as a log: VS Code can still read it, can the guard?
t=Path(tempfile.mkdtemp(prefix="rv ")).resolve();(t/"home/.claude/rules").mkdir(parents=True);(t/"proj").mkdir();f=t/"proj/k.md";f.write_text("# K\n"+K+"\n- b\n")
import subprocess
h=subprocess.Popen([T.SHELLS["5.1"],"-nop","-c",f"$f=[IO.File]::Open('{f}','Open','ReadWrite','ReadWrite'); 'open'; Start-Sleep 60"],stdout=subprocess.PIPE,text=True);print(h.stdout.readline().strip(),"| another program can read it:",K[6:] in f.read_text())
d=T.call("apply_patch",f"*** Begin Patch\n*** Update File: k.md\n*** Move to: {t/'home/.claude/rules/k.md'}\n@@\n-- b\n+- c\n*** End Patch\n",t/"proj");print("moved in while another program writes to it: guard says",T.denied(T.hook(sh,T.GUARD,d,T.env_for(t/"home",RV/"new/plugin"))));h.kill()
