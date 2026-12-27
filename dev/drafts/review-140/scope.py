import sys,random,json,subprocess,os,tempfile,collections
from concurrent.futures import ThreadPoolExecutor
seed=int(sys.argv[1]);N=int(sys.argv[2]);R=random.Random(seed)
CONFS=[None,"/home/kr/work","/home/kr/.claude-work","/home/kr/my work","/home/kr/工 作","/home/kr/工作","/home/kr/a.b c","/home/kr/.claude"]
PIECE=["cd ","; "," && ","'",'"',"\\ ","\\","/","//","/./","$HOME","~","/home/kr","{N}","{N}","{N}",".claude","projects","/projects","rules/x.md","/rules/","skills/a/SKILL.md","self-improve/log.md","p/memory/MEMORY.md","/memory/a.md","memory","*/","$d","d=","${d}/"," >> ","echo KEY "," ","\n","\t","CLAUDE_CONFIG_DIR","$CLAUDE_CONFIG_DIR","${CLAUDE_CONFIG_DIR}/","-x","é",",","(",")","`","Set-Location ","pushd ",".","..","=",":","n","r"]
def cmd(name):
    if R.random()<.5:
        s="".join(R.choice(PIECE) for _ in range(R.randint(4,14)))
    else:
        q=lambda:R.choice(["","","'",'"',"\\"]); g=lambda:R.choice(["","","","; "," && ","\n"," "])
        s=R.choice(["cd ","pushd ","d=","cat ","Set-Location "])+q()+R.choice(["$HOME","~","/home/kr","..",""])+q()+R.choice(["/","/","\\",""])+q()+R.choice(["{N}","{N}",".claude"])+q()+R.choice(["","/","/projects","/projects/p"])+q()+R.choice(["; "," && ","\n",")","|"])+g()+"echo KEY >> "+q()+R.choice(["rules/x.md","./rules/x.md","p/memory/M.md","*/memory/M.md","memory/M.md","$d/rules/x.md","skills/s/SKILL.md"])+q()
    return s.replace("{N}",name)
def ask_ps(ver,conf,texts):      # the PowerShell guard's Test-Scope, in one process
    import shutil,pathlib
    d=pathlib.Path(tempfile.mkdtemp(dir=os.environ["RV"]));shutil.copytree(os.environ["RV"]+f"/{ver}/plugin/hooks/win",d/"win");w=d/"win"
    src=(w/"secret-guard.ps1").read_text(encoding="utf-8-sig");src=src[:src.index("function Test-Ask {")]
    (w/"cut.ps1").write_text(src+"\n$o = New-Object Text.StringBuilder\nforeach ($l in [IO.File]::ReadAllLines($env:CASES)) { [void]$o.Append($(if (Test-Scope $l) { '1' } else { '0' })) }\n[IO.File]::WriteAllText($env:ANSWERS, $o.ToString())\n",encoding="utf-8-sig")
    (d/"in").write_bytes("".join(json.dumps("C:/Users/kr/proj\n"+t,ensure_ascii=False)[1:-1]+"\n" for t in texts).encode())
    env=dict(os.environ,CASES=str(d/"in"),ANSWERS=str(d/"out"));env.pop("CLAUDE_CONFIG_DIR",None)
    if conf: env["CLAUDE_CONFIG_DIR"]=conf.replace("/home/","C:/Users/")
    p=subprocess.run([os.environ["PWSH"],"-NoProfile","-ExecutionPolicy","Bypass","-File",str(w/"cut.ps1")],env=env,capture_output=True);out=(d/"out").read_bytes()
    assert len(out)==len(texts) and not p.stderr.strip(),(p.stderr[:400],len(out));return out
def ask(ver,conf,texts):
    if os.environ.get("PWSH"): return ask_ps(ver,conf,texts)
    src=open(os.environ["RV"]+f"/{ver}/plugin/hooks/secret-guard.sh",encoding="utf-8").read(); src=src[:src.index('if [ "${1:-}" = "--parse" ]')]
    f=tempfile.NamedTemporaryFile("w",encoding="utf-8",newline="\n",delete=False,suffix=".sh",dir=os.environ["RV"]);f.write(src+'\nwhile IFS= read -r l; do if in_scope "$l" Bash; then printf 1; else printf 0; fi; done\n');f.close()
    env=dict(os.environ,HOME=os.environ["RV"]);env.pop("CLAUDE_CONFIG_DIR",None)
    if conf: env["CLAUDE_CONFIG_DIR"]=conf
    p=subprocess.run([os.environ.get("TEST_BASH","bash"),f.name],input="".join(json.dumps("/home/kr/proj\n"+t,ensure_ascii=False)[1:-1]+"\n" for t in texts).encode(),env=env,capture_output=True);os.unlink(f.name)
    assert len(p.stdout)==len(texts) and not p.stderr,(p.stderr[:300],len(p.stdout));return p.stdout
def one(c):
    name=(c or "/x/.claude").rsplit("/",1)[1];t=[cmd(name) for _ in range(N)]
    if os.environ.get('PWSH'): t=[x.replace('/','\\') if R.random()<.5 else x for x in t]
    return c,t,ask("old",c,t),ask("new",c,t)
with ThreadPoolExecutor(3) as ex:
    for c,t,o,n in ex.map(one,CONFS):
        lost=[x for x,a,b in zip(t,o,n) if a>b];new=[x for x,a,b in zip(t,o,n) if a<b]
        print(c,"refused old",o.count(b"1"),"new",n.count(b"1"),"LOST",len(lost),"newly",len(new))
        for x in sorted(lost,key=len)[:4]:print("   LOST",repr(x))
        for x in sorted(new,key=len)[:3]:print("   newly",repr(x))

