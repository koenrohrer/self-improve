"""sweep.py PLUGIN N TO_MS [AT_ONCE]: 2 x N one-shot `claude -p` sessions with a stand-in for the model and made-up homes; does the plugin's lock stay when the program has ended, and is the next save refused (row 110)?
Another Stop hook that lasts 0 to TO_MS ms moves the moment at which Claude Code ends the plugin's own; a third one says by which signal. Ends with a line `sessions ...` that a plan can judge."""
import json,os,shutil,subprocess,sys,tempfile,threading,time,collections
from http.server import BaseHTTPRequestHandler,ThreadingHTTPServer
from pathlib import Path
class S(BaseHTTPRequestHandler):
    def log_message(s,*a):pass
    def out(s,b,k):
        b=b.encode();s.send_response(200);s.send_header('content-type',k);s.send_header('content-length',str(len(b)));s.end_headers();s.wfile.write(b)
    def do_GET(s): s.send_response(404);s.send_header('content-length','0');s.end_headers()
    do_HEAD=do_GET
    def do_POST(s):
        body=json.loads(s.rfile.read(int(s.headers.get('content-length',0))) or b'{}')
        if 'count_tokens' in s.path: return s.out('{"input_tokens":10}','application/json')
        msg={'id':'msg_1','type':'message','role':'assistant','model':body.get('model','m'),'content':[],'stop_reason':None,'stop_sequence':None,'usage':{'input_tokens':10,'output_tokens':1}}
        ev=[('message_start',{'message':msg}),('content_block_start',{'index':0,'content_block':{'type':'text','text':''}}),('content_block_delta',{'index':0,'delta':{'type':'text_delta','text':'done'}}),('content_block_stop',{'index':0}),('message_delta',{'delta':{'stop_reason':'end_turn','stop_sequence':None},'usage':{'output_tokens':5}}),('message_stop',{})]
        s.out(''.join(f'event: {k}\ndata: {json.dumps({**d,"type":k})}\n\n' for k,d in ev),'text/event-stream')
srv=ThreadingHTTPServer(('127.0.0.1',0),S);threading.Thread(target=srv.serve_forever,daemon=True).start()
from concurrent.futures import ThreadPoolExecutor
NT=os.name=='nt'; plugin=Path(sys.argv[1]).resolve().as_posix(); N=int(sys.argv[2]); TO=int(sys.argv[3]); AT=int(sys.argv[4]) if len(sys.argv)>4 else 4
BASH=r'C:\Program Files\Git\bin\bash.exe' if NT else 'bash'; CLAUDE=shutil.which('claude'); c=collections.Counter(); at=[]; errs=[]; L=threading.Lock()
def one(i):
    t=Path(tempfile.mkdtemp(prefix='lk-')).resolve();h=t/'home';p=h/'proj';p.mkdir(parents=True);subprocess.run(['git','init','-q',str(p)]);ms=TO*i//max(N-1,1)
    env={**(os.environ if NT else {'PATH':os.environ['PATH'],'LANG':'C.UTF-8'}),'HOME':str(h),'USERPROFILE':str(h),'TMPDIR':str(t),'ANTHROPIC_BASE_URL':f'http://127.0.0.1:{srv.server_port}','ANTHROPIC_API_KEY':'not-a-key','CLAUDE_CODE_DISABLE_NONESSENTIAL_TRAFFIC':'1','DISABLE_AUTOUPDATER':'1','CLAUDE_PLUGIN_ROOT':plugin}
    if NT: env['CLAUDE_CODE_GIT_BASH_PATH']=BASH
    si=lambda *a,s='':subprocess.run([BASH,plugin+'/hooks/si.sh',*a],env=env,cwd=p,input=s.encode(),capture_output=True).stdout.decode('utf-8','replace')
    si('note','portkey',s='The gateway listens on port 8787\n');si('note','grafana',s='Dashboards live in folder ops\n');sig=(t/'sig').as_posix()
    probe=t/'probe.json';probe.write_text(json.dumps({'hooks':{'Stop':[{'hooks':[{'type':'command','command':f"sleep {ms/1000:.3f}"},{'type':'command','async':True,'command':f"for s in HUP INT TERM; do trap \"echo $s >> '{sig}'; exit\" $s; done; echo start >> '{sig}'; sleep 9 & wait; echo end >> '{sig}'"}]}]}}))
    for turn in range(2):
        r=subprocess.run([CLAUDE,'-p','Which port does the portkey gateway use, and where are the grafana dashboards?','--model','claude-sonnet-5-6','--plugin-dir',plugin,'--settings',str(probe)],env=env,cwd=p,capture_output=True,timeout=100,stdin=subprocess.DEVNULL)
        lock=h/'.claude/self-improve/note.lock';left=lock.exists() and (time.sleep(.5) or lock.exists());o=si('note','jira',s=f'The project key is OPS{turn}\n') if left else ''
        with L:
            c['sessions']+=1;c['ended with 0']+=r.returncode==0;c['left']+=bool(left);c['refused']+='Not saved: another' in o
            if left: at.append(ms)
            if r.returncode and len(errs)<2: errs.append((r.stdout+r.stderr).decode('utf-8','replace')[:300])
        lock.unlink(missing_ok=True)
    tables=sorted(x.name for x in (h/'.claude/self-improve').iterdir() if '.tmp' in x.name)
    with L: c['signals: '+(' '.join((t/'sig').read_text().split()) if (t/'sig').exists() else 'none')]+=1; c['homes with a half-written file']+=bool(tables)
    shutil.rmtree(t,ignore_errors=True)
with ThreadPoolExecutor(AT) as ex: list(ex.map(one,range(N)))
for k,v in c.items(): print(v,k)
print('left at ms:',sorted(at),*errs); print(f"sessions {c['sessions']} ended {c['ended with 0']} left {c['left']} refused {c['refused']}")
