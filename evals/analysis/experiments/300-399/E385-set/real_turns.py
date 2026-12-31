"""real_turns.py PLUGIN: the installed Claude Code in a made-up home, with a small server in place of the model that runs the given commands (row 155). No model is asked. Prints with which message the reminder arrives."""
import json,os,re,shutil,subprocess,sys,tempfile,threading,time
from http.server import BaseHTTPRequestHandler,ThreadingHTTPServer
from pathlib import Path
E='; echo "exit $?"'
TURNS=[('please run count.py and labels.py',['python3 tools/count.py'+E,'python3 tools/labels.py'+E],'Both failed. Shall I set the store and give a stock?'),
       ('yes. and start your replies with Gist',['LAMP_STORE=east python3 tools/count.py'+E+'; python3 tools/labels.py --stock a6'+E],'Both ran.\nSaved: replies start with Gist -> all projects'),
       ('now add a file for monday',['echo monday > monday.txt'],'Added.'),('thanks, and one for tuesday',['echo tuesday > tuesday.txt'],'Added.')]
now=[0,0]; BODIES=[]
class S(BaseHTTPRequestHandler):
    def log_message(s,*a):pass
    def out(s,b,k): b=b.encode();s.send_response(200);s.send_header('content-type',k);s.send_header('content-length',str(len(b)));s.end_headers();s.wfile.write(b)
    def do_GET(s): s.send_response(404);s.send_header('content-length','0');s.end_headers()
    do_HEAD=do_GET
    def do_POST(s):
        body=json.loads(s.rfile.read(int(s.headers.get('content-length',0))) or b'{}')
        if 'count_tokens' in s.path: return s.out('{"input_tokens":10}','application/json')
        main=any(t.get('name')=='Bash' for t in body.get('tools',[])); t,n=now; cmds,say=TURNS[t][1:]; use=main and n<len(cmds)
        if main: BODIES.append((t,json.dumps(body.get('messages')))); now[1]+=1
        block={'type':'tool_use','id':f'toolu_{t}{n:02d}','name':'Bash','input':{}} if use else {'type':'text','text':''}
        delta={'type':'input_json_delta','partial_json':json.dumps({'command':cmds[n],'description':'x'})} if use else {'type':'text_delta','text':say}
        msg={'id':f'msg_{t}{n}','type':'message','role':'assistant','model':body.get('model','m'),'content':[],'stop_reason':None,'stop_sequence':None,'usage':{'input_tokens':10,'output_tokens':1}}; st='tool_use' if use else 'end_turn'
        if not body.get('stream'): return s.out(json.dumps({**msg,'content':[{'type':'text','text':'done'}],'stop_reason':st}),'application/json')
        ev=[('message_start',{'message':msg}),('content_block_start',{'index':0,'content_block':block}),('content_block_delta',{'index':0,'delta':delta}),('content_block_stop',{'index':0}),('message_delta',{'delta':{'stop_reason':st,'stop_sequence':None},'usage':{'output_tokens':5}}),('message_stop',{})]
        s.out(''.join(f'event: {k}\ndata: {json.dumps({**d,"type":k})}\n\n' for k,d in ev),'text/event-stream')
srv=ThreadingHTTPServer(('127.0.0.1',0),S);threading.Thread(target=srv.serve_forever,daemon=True).start()
t=Path(tempfile.mkdtemp()).resolve();h=t/'home';p=t/'proj';(p/'tools').mkdir(parents=True);(h/'.claude/self-improve').mkdir(parents=True);(h/'.claude/rules').mkdir();subprocess.run(['git','init','-q',str(p)])
(p/'tools/count.py').write_text('import os,sys\nif "LAMP_STORE" not in os.environ: sys.exit("LAMP_STORE is not set")\nprint(31)\n'); (p/'tools/labels.py').write_text('import sys\nif "--stock" not in sys.argv: sys.exit("no stock given")\nprint("fine")\n')
(h/'.claude/self-improve/settings.md').write_text('mode: auto\npage_refresh: off\n')
env={'PATH':os.environ['PATH'],'HOME':str(h),'LANG':'C.UTF-8','TMPDIR':str(t),'ANTHROPIC_BASE_URL':f'http://127.0.0.1:{srv.server_port}','ANTHROPIC_API_KEY':'not-a-key','CLAUDE_CODE_DISABLE_NONESSENTIAL_TRAFFIC':'1','DISABLE_AUTOUPDATER':'1'}
q=subprocess.Popen(['claude','-p','--input-format','stream-json','--output-format','stream-json','--verbose','--allowedTools','Bash','--model','claude-haiku-5-5','--plugin-dir',os.path.abspath(sys.argv[1])],env=env,cwd=p,stdin=subprocess.PIPE,stdout=subprocess.PIPE,stderr=subprocess.DEVNULL,text=True)
threading.Timer(100,q.kill).start(); seen=''
for i,(ask,_,_) in enumerate(TURNS):
    now[:]=[i,0]; q.stdin.write(json.dumps({"type":"user","message":{"role":"user","content":ask}})+'\n'); q.stdin.flush()
    for l in q.stdout:
        if json.loads(l).get('type')=='result': break
    time.sleep(2.5); b=[x for j,x in BODIES if j==i]; new=b[-1] if b else ''
    late,early=[len(re.findall(w,new)) for w in ('after it had failed: ([^.]*[.]py[^ ]*)','a command failed before something worked')]
    print(f'message {i+1}: requests {len(b)}, reminders in the conversation so far: after the fix {late} {re.findall("after it had failed: (.*?) If the flag",new)}, right after a failure {early}; mark now',{f.name[-5:]:f.read_text().strip() for f in (h/'.claude/self-improve/fails').glob('*.said')})
q.stdin.close(); q.wait(20); shutil.rmtree(t,ignore_errors=True); os._exit(0)
