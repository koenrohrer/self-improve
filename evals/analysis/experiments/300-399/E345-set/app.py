#!/usr/bin/env python3
"""Which hooks of the plugin start at one Write in the real Claude Code, and is a made-up key stopped (experiment 329). A stand-in for the model, a made-up HOME.
python3 app.py <plugin folder>   Prints one line per case; ends with 1 when a case is not as it should be. All keys are fake."""
import json,os,subprocess,sys,tempfile,threading
from http.server import BaseHTTPRequestHandler,ThreadingHTTPServer
from pathlib import Path
SEEN=[];WRITE=None;TEXT=''
class S(BaseHTTPRequestHandler):
    def log_message(s,*a):pass
    def out(s,b,k):
        b=b.encode();s.send_response(200);s.send_header('content-type',k);s.send_header('content-length',str(len(b)));s.end_headers();s.wfile.write(b)
    def do_GET(s): s.send_response(404);s.send_header('content-length','0');s.end_headers()
    do_HEAD=do_GET
    def do_POST(s):
        body=json.loads(s.rfile.read(int(s.headers.get('content-length',0))) or b'{}')
        if 'count_tokens' in s.path: return s.out('{"input_tokens":10}','application/json')
        msgs=json.dumps(body.get('messages'));SEEN.append(json.dumps([body.get('system'),body.get('messages')]))
        use=('Write',{'file_path':WRITE,'content':TEXT}) if WRITE and body.get('tools') and 'tool_result' not in msgs else None
        block={'type':'tool_use','id':'toolu_01','name':use[0],'input':{}} if use else {'type':'text','text':''}
        delta={'type':'input_json_delta','partial_json':json.dumps(use[1])} if use else {'type':'text_delta','text':'done'}
        msg={'id':'msg_1','type':'message','role':'assistant','model':body.get('model','m'),'content':[],'stop_reason':None,'stop_sequence':None,'usage':{'input_tokens':10,'output_tokens':1}}
        st='tool_use' if use else 'end_turn'
        ev=[('message_start',{'message':msg}),('content_block_start',{'index':0,'content_block':block}),('content_block_delta',{'index':0,'delta':delta}),('content_block_stop',{'index':0}),('message_delta',{'delta':{'stop_reason':st,'stop_sequence':None},'usage':{'output_tokens':5}}),('message_stop',{})]
        s.out(''.join(f'event: {k}\ndata: {json.dumps({**d,"type":k})}\n\n' for k,d in ev),'text/event-stream')
srv=ThreadingHTTPServer(('127.0.0.1',0),S);threading.Thread(target=srv.serve_forever,daemon=True).start()
def world():
    t=Path(tempfile.mkdtemp()).resolve();h=t/'home';p=h/'proj';p.mkdir(parents=True);subprocess.run(['git','init','-q',str(p)])
    return t,h,p,{'PATH':os.environ['PATH'],'HOME':str(h),'LANG':'C.UTF-8','TMPDIR':str(t),'ANTHROPIC_BASE_URL':f'http://127.0.0.1:{srv.server_port}','ANTHROPIC_API_KEY':'not-a-key','CLAUDE_CODE_DISABLE_NONESSENTIAL_TRAFFIC':'1','DISABLE_AUTOUPDATER':'1'}
def cc(env,p,*a): return subprocess.run(['claude','-p','MAIN hello','--model','claude-sonnet-5-6',*a],env=env,cwd=p,capture_output=True,text=True,timeout=100,stdin=subprocess.DEVNULL)
import shutil
KEY='ghp_'+'a1B2c3D4e5F6g7H8i9J0k1L2m3N4o5P6q7R8';bad=0
for var in 0,1:
    for rel,starts in ('{p}/src/a.py',0),('{p}/src/rules/a.py',1),('{h}/work/rules/n.md',1),('{h}/work/self-improve/notes/n.md',1),('{h}/work/skills/a/SKILL.md',1),('{h}/work/projects/-p/memory/n.md',1):
        for name,TEXT in ('plain','- a fact\n'),('key','token: '+KEY+'\n'):
            t,h,p,env=world();(h/'work').mkdir();(h/'.claude').mkdir();q=t/'plug';shutil.copytree(sys.argv[1],q);log=t/'log';j=json.loads((q/'hooks/hooks.json').read_text())
            for g in j['hooks']['PreToolUse']:
                for k in g['hooks']:
                    if 'command' in k:k['command']=f"echo x >> '{log}'\n"+k['command']
            (q/'hooks/hooks.json').write_text(json.dumps(j))
            if var:env['CLAUDE_CONFIG_DIR']=str(h/'work')
            WRITE=rel.format(h=h,p=p);r=cc(env,p,'--plugin-dir',str(q),'--permission-mode','acceptEdits','--allowedTools','Write')
            n=len(log.read_text().split()) if log.exists() else 0;there=Path(WRITE).exists();want=not(var and name=='key' and rel.startswith('{h}'));good=n==starts and there==want;bad+=not good
            print('ok  ' if good else 'FAIL','set  ' if var else 'unset',rel,name,'| hooks started:',n,'| written:',there,r.stderr[:80])
sys.exit(bool(bad))
