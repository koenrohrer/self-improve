import json,os,shutil,subprocess,sys,tempfile,threading
from http.server import BaseHTTPRequestHandler,ThreadingHTTPServer
from pathlib import Path
SEEN=[]; PL=sys.argv[1]  # the plugin folder. Real Claude Code from PATH, a made-up home, a stand-in for the model's server on this machine; no account, no model
class S(BaseHTTPRequestHandler):
    def log_message(s,*a):pass
    def out(s,b,k):
        b=b.encode();s.send_response(200);s.send_header('content-type',k);s.send_header('content-length',str(len(b)));s.end_headers();s.wfile.write(b)
    def do_GET(s): s.send_response(404);s.send_header('content-length','0');s.end_headers()
    do_HEAD=do_GET
    def do_POST(s):
        body=json.loads(s.rfile.read(int(s.headers.get('content-length',0))) or b'{}')
        if 'count_tokens' in s.path: return s.out('{"input_tokens":10}','application/json')
        tools=[t.get('name') for t in body.get('tools',[])]; msgs=json.dumps(body.get('messages')); allt=json.dumps([body.get('system'),body.get('messages')])
        sub='SUBTASK-XYZ' in msgs and 'MAINTASK-XYZ' not in msgs
        if tools: SEEN.append((('sub' if sub else 'main'),allt))
        done='tool_result' in msgs; ag=next((t for t in tools if t in('Agent','Task')),None)
        use=(ag,{'description':'x','prompt':'SUBTASK-XYZ say ok','subagent_type':'general-purpose','run_in_background':False}) if tools and ag and not done and not sub and AGENT else None
        block={'type':'tool_use','id':'toolu_01','name':use[0],'input':{}} if use else {'type':'text','text':''}
        delta={'type':'input_json_delta','partial_json':json.dumps(use[1])} if use else {'type':'text_delta','text':'done'}
        msg={'id':'msg_1','type':'message','role':'assistant','model':body.get('model','m'),'content':[],'stop_reason':None,'stop_sequence':None,'usage':{'input_tokens':10,'output_tokens':1}}
        st='tool_use' if use else 'end_turn'
        if not body.get('stream'): return s.out(json.dumps({**msg,'content':[{'type':'text','text':'done'}],'stop_reason':st}),'application/json')
        ev=[('message_start',{'message':msg}),('content_block_start',{'index':0,'content_block':block}),('content_block_delta',{'index':0,'delta':delta}),('content_block_stop',{'index':0}),('message_delta',{'delta':{'stop_reason':st,'stop_sequence':None},'usage':{'output_tokens':5}}),('message_stop',{})]
        s.out(''.join(f'event: {k}\ndata: {json.dumps({**d,"type":k})}\n\n' for k,d in ev),'text/event-stream')
srv=ThreadingHTTPServer(('127.0.0.1',0),S);threading.Thread(target=srv.serve_forever,daemon=True).start()
def run(name,conf,save=False,agent=False):
    global AGENT;AGENT=agent;SEEN.clear()
    t=Path(tempfile.mkdtemp()).resolve();h=t/'home';p=(h if INHOME else t)/'proj';p.mkdir(parents=True);(h/'.claude/rules').mkdir(parents=True)
    subprocess.run(['git','init','-q',str(p)])
    env={'PATH':os.environ['PATH'],'HOME':str(h),'LANG':'C.UTF-8','TMPDIR':str(t),'ANTHROPIC_BASE_URL':f'http://127.0.0.1:{srv.server_port}','ANTHROPIC_API_KEY':'not-a-key','CLAUDE_CODE_DISABLE_NONESSENTIAL_TRAFFIC':'1','DISABLE_AUTOUPDATER':'1'}
    if conf: (h/'work').mkdir();env['CLAUDE_CONFIG_DIR']=str(h/'work')
    r=subprocess.run(['bash',PL+'/hooks/si.sh','note','conventions','--ok'],input='Deploys MARKERNOTE go out on Tuesdays\n',text=True,capture_output=True,env=env,cwd=p)
    where=[str(f.relative_to(h)) for f in h.rglob('*.md') if 'MARKERNOTE' in f.read_text()]
    q=subprocess.run(['claude','-p','MAINTASK-XYZ hello','--plugin-dir',PL,'--model','claude-sonnet-5-6'],env=env,cwd=p,capture_output=True,text=True,timeout=100,stdin=subprocess.DEVNULL)
    res={k:{'requests':sum(a==k for a,_ in SEEN),'note':any('MARKERNOTE' in x for a,x in SEEN if a==k),'note in rules block':any('rules/conventions.md' in x and 'MARKERNOTE' in x for a,x in SEEN if a==k),'plugin rules':any('Self-improvement rules' in x for a,x in SEEN if a==k),'self-improve text':any('self-improve' in x for a,x in SEEN if a==k)} for k in('main','sub')}
    print(name,'| save:',r.stdout.strip()[:120],r.stderr.strip()[:120],'| in',where,'| rc',q.returncode,q.stderr[:200]);print('   ',json.dumps(res));GOOD.append(res['main']['note in rules block'] and (not agent or res['sub']['note in rules block']));shutil.rmtree(t,ignore_errors=True)
INHOME='outside' not in sys.argv;GOOD=[]
run('default',False);run('CONFIG_DIR',True);run('default+agent',False,agent=True);run('CONFIG_DIR+agent',True,agent=True)
print(sum(GOOD),'of',len(GOOD),'with the note in every session that has to have it');sys.exit(0 if all(GOOD) else 1)
