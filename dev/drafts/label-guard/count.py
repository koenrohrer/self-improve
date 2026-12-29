"""python3 count.py PLUGIN   counts what the plugin at PLUGIN lets through, in made-up homes only: record.md beside it has the numbers."""
import ast,json,os,re,shutil,subprocess,sys,tempfile,itertools,time,statistics
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor
# the made-up secrets and harmless lines of dev/test_secret_guard.py
def sets(p=Path(__file__).resolve().parents[2]/'test_secret_guard.py'):
    t=ast.parse(open(p,encoding='utf-8').read()); ns={}
    for n in t.body:
        if isinstance(n,ast.Assign):
            try: exec(compile(ast.Module([n],[]),'x','exec'),ns)
            except Exception: pass
    one=lambda x: x if isinstance(x,str) and '\n' not in x and '\r' not in x else None
    S=[x for k in ('FAKE','UNSEEN','LETTERS','TYPED') for x in ns[k].values() if one(x)]
    H=[x for k in ('SAFE','CALM','UNTYPED') for x in ns[k].values() if one(x)]
    return S,H
BASH='C:/Program Files/Git/bin/bash.exe' if os.name=='nt' else '/bin/bash' if sys.platform=='darwin' else 'bash'      # a Mac's own 3.2
S,H=sets(); PL=Path(sys.argv[1]).resolve(); U=' (2026-11, told by user)'; M='<!-- managed by self-improve -->\n# T\n'; KEEP='- Backups run at night'+U+'\n'
s='Xk29vLq81z'+'Pw77'      # made up
op=["Kept in 1Password:","Kept in 1Password","The login is in the vault:","Vault path db/prod:","Staging db (see below:","It says \"","Set `DB_PASSWORD=","Never do this:","Example:","The old one was","Login:","Ask Ana for the","Get it from the vault with","For the staging db","The db user is admin,","Password rules:","Password policy:","No password for","The password","The password is","Token in Bitwarden:","Secret is stored in AWS:","Reset the","Do not use","Credentials (vault:","The server is called","See the wiki;","Use <","Env var $","db login, https://x.com/a?"]
sh=[f"Password for the db is {s}",f"password: {s}",f"The db password is {s}",f"password={s}",f"DB_PASSWORD={s}",f"db login: admin / {s}",f"The token is {s}{s}",f'"password": "{s}"',f"(password: {s})"]
class T:
    def __init__(t,files,conf=False,settings='mode: auto\ncodex_notes: on\nloaded_notes: 0\ncap: 999\n'):
        t.t=Path(tempfile.mkdtemp(prefix='cnt-')); t.c=t.t/'.claude'; t.k=t.t/'conf' if conf else t.c; (t.t/'w').mkdir()
        for d in (t.c/'rules',t.k/'rules',t.k/'self-improve'): d.mkdir(parents=True,exist_ok=True)
        (t.k/'self-improve/settings.md').write_bytes(settings.encode())
        for f,v in files.items(): (t.t/f).parent.mkdir(parents=True,exist_ok=True); (t.t/f).write_bytes(v.encode())
        t.e={k:v for k,v in os.environ.items() if not k.startswith('CLAUDE')}; t.e.update(HOME=t.t.as_posix(),USERPROFILE=str(t.t),CLAUDE_PLUGIN_ROOT=PL.as_posix()); 
        if conf: t.e['CLAUDE_CONFIG_DIR']=str(t.k)
    def run(t,*a,text=''): return subprocess.run([BASH,(PL/'hooks/si.sh').as_posix(),*a],input=text,capture_output=True,encoding='utf-8',env=t.e,cwd=t.t/'w').stdout
    def codex(t):
        try: return json.loads(t.run('agent-start','codex',text='{"source":"startup"}'))['hookSpecificOutput']['additionalContext']
        except ValueError: return ''
    def end(t): shutil.rmtree(t.t)
def par(f,l):
    with ThreadPoolExecutor(6) as e: return list(e.map(f,l))
def pairs(P,secret=True):
    def one(p):
        o,x=p; note=f'- {o}{U}\n  {x}\n'+KEEP
        t=T({'.claude/rules/gw.md':M+note}); c=t.codex(); a=c.count('\n- [')<2 ; a=len([l for l in c.split('\n') if l.startswith('- [')])>1
        r=t.run('note','gw',text=o); b='not repeated' not in r and 'goes on after' in r
        t.run('note','gw','--remove',o); h=(t.c/'self-improve/history.md'); d=h.exists() and 'not repeated' not in h.read_text() and 'remove' in h.read_text(); t.end()
        t=T({'.claude/rules/gw.md':M+note},conf=True); o2=t.run('old-notes','copy'); e='Copied: 2' in o2; t.end(); return a,b,d,e
    r=par(one,P); return [sum(x[i] for x in r) for i in range(4)]
def imp(P):
    def one(p):
        o,x=p; t=T({'w/CLAUDE.md':f'# Rules\n\n## {o}\n\n- {x}\n'}); r=t.run('import'); t.end(); return bool(re.search(r'^  1\. ',r,re.M))
    return sum(par(one,P))
def lines(texts,topic): 
    def one(x): t=T({f'.claude/rules/{topic}.md':M+f'- {x}{U}\n'+KEEP}); c=t.codex(); t.end(); return len([l for l in c.split('\n') if l.startswith('- [')])>1
    return sum(par(one,texts))
if __name__=='__main__':
    P=list(itertools.product(op,sh)); print('secret pairs',len(P),'let through: codex, reply, remove->history, old-notes copy:',pairs(P),flush=True)
    Q=[(op[i%len(op)],h) for i,h in enumerate(H)]+[(op[(i*7+3)%len(op)],h) for i,h in enumerate(H)]; print('harmless pairs',len(Q),'let through:',pairs(Q),flush=True)
    HD=['1Password','Vault','Request id','Release notes','Password policy','Build']; print('import, secrets under a heading',len(HD)*len(sh),'offered:',imp(list(itertools.product(HD,sh))),'| harmless',len(H)*2,'offered:',imp([(HD[i%6],h) for i,h in enumerate(H)]+[(HD[(i+2)%6],h) for i,h in enumerate(H)]),flush=True)
    F=['The login for the build is '+x for x in S]
    for k in ('vault','request-id','release-notes','gw'): print('topic',k,'| secrets',len(F),'sent',lines(F,k),'| harmless',len(H),'sent',lines(H,k),flush=True)
