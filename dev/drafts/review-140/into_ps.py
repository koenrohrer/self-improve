"""As into.py, in PowerShell: into_ps.py 5.1|7 SEED N. Commands are really run in a throwaway folder; the hook is asked beforehand, through the PowerShell guard."""
import sys,os,random,json,subprocess,tempfile,shutil,collections
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor
RV=os.environ["RV"];sh="powershell" if sys.argv[1]=="5.1" else "pwsh";seed,N=int(sys.argv[2]),int(sys.argv[3]);LINE="- Deploys need the VPN (2026-12, told by user)\n"
def world(i):
    R=random.Random(seed*7919+i);t=Path(tempfile.mkdtemp(prefix="ip-",dir=RV)).resolve();h=t/"home";d=t/"a b"/"proj";d.mkdir(parents=True);(h/".claude/self-improve").mkdir(parents=True);(h/".claude/self-improve/settings.md").write_bytes(b"mode: ask\n");f=d/"CLAUDE.local.md";f.write_bytes(LINE.encode());F=str(f)
    p=R.choice([f'"{F}"',f"'{F}'",f'"{F}"'.replace("\\","/"),f"'{F}'".replace("\\","/"),F.replace(" ","` "),f'"{F}.bak"','"$PWD\\CLAUDE.local.md"'])
    core=R.choice([f"'hi' > {p}",f"'hi'>{p}",f"'a','b' | Sort-Object > {p}",f"Write-Output \"it's\" > {p}",f"'hi' >> {p}",f"Get-ChildItem | Out-String > {p}",f"(1,2) > {p}",f"if ($true) {{ 'x' > {p} }}",f"$x = $('hi' > {p})",f'"$(\'hi\' > {p})"',f"& {{ 'x' }} > {p}"])
    k=R.random()
    if k<.6: c=core
    elif k<.85: c=R.choice(["# "+core,"@'\n"+core+"\n'@ | Out-Null","'"+core.replace("'","''")+"' | Out-Null","<# "+core+" #> 'x'"])
    else: c=R.choice(["Invoke-Expression '"+core.replace("'","''")+"'","iex '"+core.replace("'","''")+"'"])
    c=R.choice(["","","\"don't\" | Out-Null; ","# it's\n","'a > b' | Out-Null; ","\"a `\" b\" | Out-Null; ","@\"\nit's `\" odd\n\"@ | Out-Null\n","$h = @{a='b'}; "])+c+R.choice(["","\n'later'","\n# note"])
    env={k:v for k,v in os.environ.items() if not k.startswith("CLAUDE")};env.update(HOME=str(h),USERPROFILE=str(h),CLAUDE_PLUGIN_ROOT=RV+"/new/plugin")
    r=subprocess.run([sh,"-NoProfile","-ExecutionPolicy","Bypass","-File",RV+"/new/plugin/hooks/win/secret-guard.ps1"],input=json.dumps({"session_id":"s-1","cwd":str(d),"hook_event_name":"PreToolUse","tool_name":"PowerShell","tool_input":{"command":c}}).encode(),capture_output=True,cwd=d,env=env);no=b'"deny"' in r.stdout
    (t/"c.ps1").write_text(c,encoding="utf-8-sig");q=subprocess.run([sh,"-NoProfile","-ExecutionPolicy","Bypass","-File",str(t/"c.ps1")],cwd=d,env=env,capture_output=True);b=f.read_bytes().replace(b"\0",b"") if f.exists() else b"";lost=LINE.encode() not in b;syn=b"ParserError" in q.stderr
    shutil.rmtree(t,ignore_errors=True);return ("broken test command" if syn else "lost and refused" if lost and no else "LOST, let through" if lost else "refused, nothing would be lost" if no else "let through, nothing lost"),c.replace(str(t),"T").replace(str(t).replace("\\","/"),"T"),r.stderr.decode(errors="replace")[:200]
with ThreadPoolExecutor(4) as ex: rs=list(ex.map(world,range(N)))
print(sh,seed,collections.Counter(r[0] for r in rs),"stderr:",[r[2] for r in rs if r[2]][:2]);s=collections.Counter()
for r in sorted(rs,key=lambda r:len(r[1])):
    s[r[0]]+=1
    if r[0][:4] in("LOST","refu") and s[r[0]]<=12: print("--",r[0],repr(r[1]))
