"""rec(TURNS): made-up turns as the lines of Claude Code's own record; a turn is a list of (command, output), or ('Edit',)."""
import json
def rec(turns):
    o=[]; n=0
    for T in turns:
        o.append({"parentUuid":None,"isSidechain":False,"type":"user","message":{"role":"user","content":"go on"}})
        for c in T:
            n+=1; b={"type":"tool_use","id":f"t{n}","name":"Edit","input":{"file_path":"src/x.py"}} if c[0]=='Edit' else {"type":"tool_use","id":f"t{n}","name":"Bash","input":{"command":c[0]}}
            o+=[{"isSidechain":False,"message":{"id":"m","type":"message","role":"assistant","content":[b]},"type":"assistant"},{"isSidechain":False,"type":"user","message":{"role":"user","content":[{"tool_use_id":f"t{n}","type":"tool_result","content":c[1] if len(c)>1 else 'ok',"is_error":False}]}}]
    return ''.join(json.dumps(x,separators=(',',':'))+'\n' for x in o)
