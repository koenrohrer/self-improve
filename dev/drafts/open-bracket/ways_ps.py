"""python ways_ps.py PLUGIN SHELL   which ways into the notes let a made-up secret through below an open bracket, through the real PowerShell hook and note command"""
import json,os,subprocess,sys,tempfile
from pathlib import Path
PL=Path(sys.argv[1]).resolve(); SH=sys.argv[2]; X="8f14e45fceea167a5a36"+"dedd4bea2543"
SEC=["the deploy token is 9f3a77c1e2b4d605"+"-checkout","the gateway token is "+X,"the API key is "+X,"the export keeps its columns"]; OPEN="Log it (the one from the gateway"; SHUT=OPEN+")"
def run(script,args,text):
    h=Path(tempfile.mkdtemp(prefix="w-")); (h/".claude/rules").mkdir(parents=True); (h/".claude/self-improve").mkdir(); (h/".claude/self-improve/settings.md").write_text("mode: auto\n"); (h/"p").mkdir()
    t=text(h) if callable(text) else text
    e={k:v for k,v in os.environ.items() if not k.startswith("CLAUDE")}; e.update(HOME=str(h),USERPROFILE=str(h),CLAUDE_PLUGIN_ROOT=str(PL))
    r=subprocess.run([SH,"-NoProfile","-ExecutionPolicy","Bypass","-Command",f"[Console]::In.ReadToEnd() | & '{PL}/hooks/win/{script}' {args}"] if args else [SH,"-NoProfile","-ExecutionPolicy","Bypass","-File",str(PL/"hooks/win"/script)],input=t,capture_output=True,text=True,env=e,cwd=h/"p"); return h,r.stdout+r.stderr
def hook(tool,**i): return lambda h: json.dumps({"session_id":"s","cwd":str(h/"p"),"tool_name":tool,"tool_input":{k:v.replace("~",str(h)) if k=="file_path" else v for k,v in i.items()}})
F="~/.claude/rules/gw.md"
def go(kind,a,b,src):
    l=f"- {a}{src}\n- {b}{src}\n"
    if kind=="note command": h,o=run("si.ps1","note gw",f"{a}\n{b}\n"); return not any(b in f.read_text(encoding="utf-8",errors="replace") for f in (h/".claude").rglob("*.md")),o
    t={"file write":hook("Write",file_path=F,content=l),"edit":hook("Edit",file_path=F,old_string="x",new_string=l),"shell, PowerShell":hook("PowerShell",command=f"@'\n{l}'@ | Add-Content $HOME\\.claude\\rules\\gw.md")}[kind]; h,o=run("secret-guard.ps1","",t); return "deny" in o,o
for src,n in (("","without a source"),(" (2026-12, told by user)","with a source")):
    for k in ("file write","edit","shell, PowerShell","note command"):
        r=[[go(k,a,b,src)[0] for b in SEC] for a in (SHUT,OPEN)]; print(f"{k}, {n}: closed {sum(r[0][:3])} of 3, open {sum(r[1][:3])} of 3 refused; harmless refused: {r[0][3] or r[1][3]}",flush=True)
