"""sweep.py PLUGIN N: 2 x N one-shot `claude -p` sessions with a stand-in for the model and a made-up HOME; does the plugin's lock stay when the program has ended (row 109)?
Another Stop hook that lasts 10 to 45 ms moves the moment at which Claude Code ends the plugin's own; a third one says by which signal."""
import json,os,subprocess,sys,tempfile,threading,time,collections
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
plugin=str(Path(sys.argv[1]).resolve());N=int(sys.argv[2]);c=collections.Counter();first=True
for i in range(N):
    t=Path(tempfile.mkdtemp(prefix='lk-')).resolve();h=t/'home';p=h/'proj';p.mkdir(parents=True);subprocess.run(['git','init','-q',str(p)])
    env={'PATH':os.environ['PATH'],'HOME':str(h),'LANG':'C.UTF-8','TMPDIR':str(t),'ANTHROPIC_BASE_URL':f'http://127.0.0.1:{srv.server_port}','ANTHROPIC_API_KEY':'not-a-key','CLAUDE_CODE_DISABLE_NONESSENTIAL_TRAFFIC':'1','DISABLE_AUTOUPDATER':'1','LKLOG':str(t/'log'),'CLAUDE_PLUGIN_ROOT':plugin}
    si=lambda *a,s='':subprocess.run(['bash',plugin+'/hooks/si.sh',*a],env=env,cwd=p,input=s,capture_output=True,text=True)
    si('note','portkey',s='The gateway listens on port 8787\n');si('note','grafana',s='Dashboards live in folder ops\n');(h/'.claude/self-improve/settings.md').open('a')
    probe=t/'probe.json';probe.write_text(json.dumps({'hooks':{'Stop':[{'hooks':[{'type':'command','command':f"sleep {.01+(i%8)*0.005:.2f}"},{'type':'command','async':True,'command':f"for s in HUP INT TERM; do trap \"echo $s >> {t}/sig; exit\" $s; done; echo start >> {t}/sig; sleep 3 & wait; echo end >> {t}/sig"}]}]}}))
    for turn in range(int(os.environ.get('TURNS','2'))):
        r=subprocess.run(['claude','-p','Which port does the portkey gateway use, and where are the grafana dashboards?','--model','claude-sonnet-5-6','--plugin-dir',plugin,'--settings',str(probe)],env=env,cwd=p,capture_output=True,text=True,timeout=100,stdin=subprocess.DEVNULL)
        lock=h/'.claude/self-improve/note.lock';c['sessions']+=1;d=f'{10+(i%8)*5:3d} ms';c['ended with 0']+=r.returncode==0
        if lock.exists():
            time.sleep(.5)
            if lock.exists(): c['lock left half a second later']+=1;c['  left at '+d]+=1; o=si('note','jira',s='The project key is OPS\n').stdout; c['save refused']+='Not saved: another' in o; lock.unlink(missing_ok=True)
    time.sleep(.3); c['probe: '+' '.join((t/'sig').read_text().split()) if (t/'sig').exists() else 'no probe']+=1
    if (t/'log').exists(): c['log: '+' '.join((t/'log').read_text().split())]+=1
    if first: print(r.stdout[:80],r.stderr[:200]); first=False
for k,v in c.items(): print(v,k)
