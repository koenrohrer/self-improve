"""noise.py PLUGIN SEED [N]: made-up turns in the form of Claude Code's own record, N of each kind; prints for each kind in how many the end of the turn finds a fix (found_fix in lib/turn.sh). Every turn's outputs are judged as the plugin does, turn by turn."""
import json,random,subprocess,sys,tempfile
from pathlib import Path
plug,seed,N=(sys.argv[1:]+['300'])[:3] if len(sys.argv)>2 else ('',0,0); N=int(N); R=random.Random(int(seed)); pick=R.choice
END=['; echo "exit $?"','; echo "exit=$?"','; echo "rc=$?"','; echo "[NAME exit $?]"']
RUN=['python3 tools/{}.py','python3 -I scripts/{}.py','node bin/{}.js','./bin/{}','make {}','npm run {}','cargo {}','bash {}.sh']
W='check labels count export sync pack report tally print render'.split(); ERR=['no stock given','LAMP_STORE is not set','error: 3 rows failed','Traceback (most recent call last):\n  File "x.py", line 3\nKeyError: 4','2 failed, 8 passed']
OK=['done','all fine','0 errors, 0 failed','error handling: tested','warning: exit 1 is retried','42 rows','failed before: 3, now: 0']
def cmd(c,e,out,rc):
    if '[NAME' in e: e=e.replace('NAME','it')
    tail=e.split('echo "')[1][:-1].replace('$?',str(rc)); return (c+e,out+'\n'+tail)
def tool(): return pick(RUN).format(pick(W))
def flag(): return pick(['--stock a6','--force','-I x','--sheet=kraft','--layout wide'])
def var(): return pick(['LAMP_STORE=east','NODE_ENV=prod','STORE=loft-3'])
EDIT={'the edit tool':lambda:('Edit',),'sed':lambda:("sed -i 's/a/b/' src/x.py",'') ,'a file written by the shell':lambda:("cat > src/x.py <<'X'\na=1\nX",'')}
def test(): return pick(['python3 -m pytest','npm test','make test','cargo test','./run_tests.sh','node test/all.js'])
def kinds():
    e=pick(END); t=tool()
    yield 'worked, output speaks of errors',[[cmd(t,e,pick(OK),0)],[cmd(t+' '+flag(),e,pick(OK),0)]]
    yield 'failed, never ran again',[[cmd(t,e,pick(ERR),pick([1,2,127]))],[('ls','a')]]
    yield 'failed, the same command again (network)',[[cmd(t,e,'connection reset',1),cmd(t,e,pick(OK),0)]]
    yield 'failed, another program worked',[[cmd('git push',e,'rejected',1)],[cmd('git status --short',e,' M a',0)]]
    yield 'a search, then one with more flags',[[cmd('grep x src',e,pick(['','grep: y: No such file']),pick([1,2])),cmd('grep -rn x src',e,'src/a:x',0)]]
    yield 'a file name typed wrong',[[cmd('python3 tools/chekc.py',e,"can't open file",2),cmd('python3 tools/check.py',e,'fine',0)]]
    for k,f in EDIT.items():
        u=test(); yield f'test failed, code repaired with {k}, test with a flag',[[cmd(u,e,pick(ERR),1),f(),cmd(u+pick([' -x',' -v',' --quiet','']),e,'8 passed',0)]]
    u=test(); yield 'test failed, repaired by the user, test with a flag',[[cmd(u,e,pick(ERR),1)],[cmd(u+' -v',e,'8 passed',0)]]
    yield 'a flag typed wrong',[[cmd(t+' --limt 5',e,'unknown option --limt',2),cmd(t+' --limit 5',e,pick(OK),0)]]
    yield 'FIX: a flag, same turn',[[cmd(t,e,pick(ERR),1),cmd(t+' '+flag(),e,pick(OK),0)]]
    yield 'FIX: a flag, next turn',[[cmd(t,e,pick(ERR),1)],[cmd(t+' '+flag(),e,pick(OK),0)]]
    yield 'FIX: a variable, next turn',[[cmd(t,e,pick(ERR),1)],[cmd(var()+' '+t,e,pick(OK),0)]]
    yield 'FIX: another step first',[[cmd(t,e,'run pull first',1)],[cmd('python3 tools/pull.py',e,'pulled 3',0),cmd(t,e,pick(OK),0)]]
def rec(turns):
    o=[]; n=0
    for T in turns:
        o.append({"parentUuid":None,"isSidechain":False,"type":"user","message":{"role":"user","content":"go on"}})
        for c in T:
            n+=1; b={"type":"tool_use","id":f"t{n}","name":"Edit","input":{"file_path":"src/x.py"}} if c[0]=='Edit' else {"type":"tool_use","id":f"t{n}","name":"Bash","input":{"command":c[0]}}
            o+=[{"isSidechain":False,"message":{"id":"m","type":"message","role":"assistant","content":[b]},"type":"assistant"},{"isSidechain":False,"type":"user","message":{"role":"user","content":[{"tool_use_id":f"t{n}","type":"tool_result","content":c[1] if len(c)>1 else 'ok',"is_error":False}]}}]
    return ''.join(json.dumps(x,separators=(',',':'))+'\n' for x in o)
if __name__!='__main__': N=0
D=Path(tempfile.mkdtemp()); names=[]
for i in range(N):
    for k,(what,turns) in enumerate(kinds()):
        if i==0: names.append(what)
        for t in range(1,len(turns)+1): (D/f'{k:02}-{i:05}-{t}').write_text(rec(turns[:t]))
if not N: names=[]
o=subprocess.run(['bash','-c','. "$1/hooks/lib/turn.sh"; for f in "$2"/*; do [ -z "$(found_fix "$f")" ] || echo "${f##*/}"; done','-',plug,str(D)],capture_output=True,text=True); print(o.stderr[:500],end='')
hit={l.rsplit('-',1)[0] for l in o.stdout.split()}
for k,w in enumerate(names): print(f'{sum(h.startswith(f"{k:02}-") for h in hit):5} of {N}  {w}')
