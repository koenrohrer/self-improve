"""A few single commands of the kind that into.py finds, and the time for long ones. into-few.py VERSION..."""
import json,subprocess,os,sys,tempfile,time
from pathlib import Path
RV=os.environ["RV"];t=Path(tempfile.mkdtemp(dir=RV));h=t/"home";d=t/"a b/proj";d.mkdir(parents=True);(h/".claude/self-improve").mkdir(parents=True);(h/".claude/self-improve/settings.md").write_text("mode: ask\n");(d/"CLAUDE.local.md").write_text("- Deploys need the VPN (2026-12, told by user)\n")
F=f"{d}/CLAUDE.local.md"
C={"plain":f'echo hi > "{F}"',"bash -c":f"bash -c 'echo hi > \"{F}\"'","bash -c, a quote later":f"bash -c 'echo hi > \"{F}\"'; echo 'later'","in backticks":f'x=`echo hi > "{F}"`',"\\ before the blank":"echo hi > "+F.replace(" ","\\ "),"\\ before the blank, in bash -c":"bash -c 'echo hi > "+F.replace(" ","\\ ")+"'; echo 'later'","behind $'it\\'s'":f"echo $'it\\'s'; echo hi > \"{F}\"",
"harmless: read":f'cat "{F}" > "{t}/o.txt"',"harmless: append":f'echo hi >> "{F}"',"harmless: text":f"git commit -m 'write > \"{F}\"'",
"200 KB here-document, then a write":"cat > n.md <<'EOF'\n"+"it's a \"line\" of > text\n"*9000+f"EOF\necho hi > \"{F}\"","200 KB of commands, the name only in a text":"echo 'a' \"b > c\" # d\n"*9000+f"echo 'write > \"{F}\"'"}
for v in sys.argv[1:]:
    for k,c in C.items():
        t0=time.time();r=subprocess.run([os.environ.get("TEST_BASH","bash"),f"{RV}/{v}/plugin/hooks/secret-guard.sh"],input=json.dumps({"session_id":"s","cwd":str(d),"hook_event_name":"PreToolUse","tool_name":"Bash","tool_input":{"command":c}}).encode(),capture_output=True,cwd=d,env=dict(os.environ,HOME=str(h),USERPROFILE=str(h),CLAUDE_PLUGIN_ROOT=f"{RV}/{v}/plugin"))
        print(v,"|",k,"|","refused" if b'"deny"' in r.stdout else "let through",f"{time.time()-t0:.2f} s",r.stderr.decode()[:100])
