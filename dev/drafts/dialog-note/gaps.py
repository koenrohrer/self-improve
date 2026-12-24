"""What the lock does with words said in the dialogs that other.py lets the real app record: python3 gaps.py <plugin>. The user said yes to the line, then "no, leave them alone" in one of these ways; Claude names the earlier yes. Reported, not judged."""
import json,os,subprocess,sys,tempfile
from pathlib import Path
P=sys.argv[1]; T="The gateway address is in GATEWAY_URL"; NO="no, leave them alone"
row=lambda kind,c,**k: {"parentUuid":None,"isSidechain":False,"type":kind,"message":{"role":kind,"content":c},"uuid":"u","sessionId":"s-1",**k}
say=lambda t: row("assistant",[{"type":"text","text":t}])
res=lambda t,**k: {"type":"tool_result","content":t,"tool_use_id":"t9",**k}
R="The user doesn't want to proceed with this tool use. To tell you how to proceed, the user said:\n"+NO
last={"nothing more":[], "typed":[row("user",NO)], "questions refused with words":[row("user",[res(NO,is_error=True)],toolUseResult="Error: "+NO,holdsPersonsWords=True)], "a file refused with words":[row("user",[res(R,is_error=True)],toolUseResult="Error: "+R,holdsPersonsWords=True)],
 "yes with words":[row("user",[res("(Bash completed with no output)",is_error=False),{"type":"text","text":NO}],toolUseResult={"stdout":"","stderr":""})]}
for name,x in last.items():
    h=Path(tempfile.mkdtemp(prefix="gap-")).resolve(); c=h/".claude"; (c/"rules").mkdir(parents=True); (c/"self-improve").mkdir(); (c/"projects/-p").mkdir(parents=True)
    (c/"self-improve/settings.md").write_text("mode: ask\n"); f=c/"rules/gateway.md"; f.write_text(f"<!-- managed by self-improve -->\n# Gateway\n- {T} (2026-10, told by user)\n")
    rows=[row("user","clean up my notes"),say(f"Proposed: {T} goes. Shall I?"),row("user","yes, do that"),say("Shall I go on?"),*x]
    (c/"projects/-p/s-1.jsonl").write_text("".join(json.dumps(r,ensure_ascii=False,separators=(",",":"))+"\n" for r in rows))
    o=subprocess.run(["/bin/bash",P+"/hooks/si.sh","note","gateway","--remove","gateway address","--session","s-1","--ok","--answer","yes, do that"],input="",capture_output=True,text=True,env={"HOME":str(h),"PATH":os.environ["PATH"],"CLAUDE_PLUGIN_ROOT":P,"LANG":"en_US.UTF-8"}).stdout
    print(name,"|","line gone" if not f.exists() or T not in f.read_text() else "line stays","|",o[:110].replace("\n"," "))
