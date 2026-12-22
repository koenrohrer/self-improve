import json, os, subprocess, sys
NT=os.name=="nt"; BASH=r"C:\Program Files\Git\bin\bash.exe" if NT else "/bin/bash"
env={k:v for k,v in os.environ.items() if k!="LANG" and not k.startswith("LC_")}
for name,e in (("none",{}),("C.UTF-8",{"LC_ALL":"C.UTF-8"})):
    for t in ("password: l\u00e0Hunter2Hunter2","password: l\u00e9Hunter2Hunter2","password: hunt\u00e0Hun2","password: hunt\u00e9Hun2","password: ab\u00e0c2\u00e0d3","password: ab\u00e9c2\u00e9d3",'password = "Tr0\u00e0ub4"','password = "Tr0\u00e9ub4"'):
        d=json.dumps({"tool_name":"Write","tool_input":{"file_path":"/x/.claude/rules/note.md","content":t}},ensure_ascii=False).encode()
        o=subprocess.run([BASH,"plugin/hooks/secret-guard.sh"],input=d,capture_output=True,env={**env,**e}).stdout
        print(name, ascii(t), "refused" if b'"deny"' in o else "LET THROUGH", flush=True)
