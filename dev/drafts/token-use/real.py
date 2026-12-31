"""real.py PLUGIN: what the installed Claude Code sends, in a made-up home, with a small server in the model's place. No model is asked.

1. What the token number of a finished helper means: the server gives every step a known use, and the main session is shown the sum it gets.
2. How large each request of an ordinary session is, without the plugin, with it, and with it when something is saved."""
import json,os,re,shutil,subprocess,sys,tempfile,threading,time
from http.server import BaseHTTPRequestHandler,ThreadingHTTPServer
from pathlib import Path
BODIES=[]; plan=None
class S(BaseHTTPRequestHandler):
    def log_message(s,*a):pass
    def out(s,b,k): b=b.encode();s.send_response(200);s.send_header('content-type',k);s.send_header('content-length',str(len(b)));s.end_headers();s.wfile.write(b)
    def do_GET(s): s.send_response(404);s.send_header('content-length','0');s.end_headers()
    do_HEAD=do_GET
    def do_POST(s):
        body=json.loads(s.rfile.read(int(s.headers.get('content-length',0))) or b'{}')
        if 'count_tokens' in s.path: return s.out('{"input_tokens":10}','application/json')
        main=any(t.get('name')=='Bash' for t in body.get('tools',[])); tool,say,use=plan(body) if main else (None,'ok',{})
        if main: BODIES.append(body)
        use={'input_tokens':10,'cache_creation_input_tokens':0,'cache_read_input_tokens':0,'output_tokens':1,**use}
        block={'type':'tool_use','id':f'toolu_{len(BODIES):03d}','name':tool[0],'input':{}} if tool else {'type':'text','text':''}
        delta={'type':'input_json_delta','partial_json':json.dumps(tool[1])} if tool else {'type':'text_delta','text':say}
        st='tool_use' if tool else 'end_turn'; msg={'id':f'msg_{len(BODIES):03d}','type':'message','role':'assistant','model':body.get('model','m'),'content':[],'stop_reason':None,'stop_sequence':None,'usage':use}
        if not body.get('stream'): return s.out(json.dumps({**msg,'content':[{'type':'text','text':'done'}],'stop_reason':st}),'application/json')
        ev=[('message_start',{'message':msg}),('content_block_start',{'index':0,'content_block':block}),('content_block_delta',{'index':0,'delta':delta}),('content_block_stop',{'index':0}),('message_delta',{'delta':{'stop_reason':st,'stop_sequence':None},'usage':{'output_tokens':use['output_tokens']}}),('message_stop',{})]
        s.out(''.join(f'event: {k}\ndata: {json.dumps({**d,"type":k})}\n\n' for k,d in ev),'text/event-stream')
srv=ThreadingHTTPServer(('127.0.0.1',0),S);threading.Thread(target=srv.serve_forever,daemon=True).start()
def session(asks,plugin,model):
    BODIES.clear(); t=Path(tempfile.mkdtemp()).resolve();h=t/'home';p=t/'proj';p.mkdir();(h/'.claude/self-improve').mkdir(parents=True);subprocess.run(['git','init','-q',str(p)]); (h/'.claude/self-improve/settings.md').write_text('mode: auto\npage_refresh: off\n')
    env={'PATH':os.environ['PATH'],'HOME':str(h),'LANG':'C.UTF-8','TMPDIR':str(t),'ANTHROPIC_BASE_URL':f'http://127.0.0.1:{srv.server_port}','ANTHROPIC_API_KEY':'not-a-key','CLAUDE_CODE_DISABLE_NONESSENTIAL_TRAFFIC':'1','DISABLE_AUTOUPDATER':'1'}
    q=subprocess.Popen(['claude','-p','--input-format','stream-json','--output-format','stream-json','--verbose','--allowedTools','Bash,Skill,Agent','--model',model,*(['--plugin-dir',plugin] if plugin else [])],env=env,cwd=p,stdin=subprocess.PIPE,stdout=subprocess.PIPE,stderr=subprocess.DEVNULL,text=True)
    k=threading.Timer(100,q.kill); k.start(); at=[]
    for a in asks:
        q.stdin.write(json.dumps({"type":"user","message":{"role":"user","content":a}})+'\n'); q.stdin.flush()
        for l in q.stdout:
            if json.loads(l).get('type')=='result': break
        at.append(len(BODIES)); time.sleep(1)
    q.stdin.close(); q.wait(20); k.cancel(); shutil.rmtree(t,ignore_errors=True); return list(BODIES),at
size=lambda x:len(json.dumps(x,ensure_ascii=False).encode())
results=lambda b:sum(c.get('type')=='tool_result' for m in b['messages'] if isinstance(m['content'],list) for c in m['content'])
# 1. the number of a helper: three steps that use 1,000 + 20,000 read from the cache, 2,000 + 30,000 and 3,000 + 40,000, each with 100 written
def helper(b):
    n=results(b)
    if 'HELPER-TASK' in json.dumps(b['messages'][0]): return ((('Bash',{'command':f'echo {n}','description':'x'}) if n<2 else None),'helped',{'input_tokens':1000*(n+1),'cache_read_input_tokens':10000*(n+2),'output_tokens':100})
    return ((('Agent',{'description':'x','prompt':'HELPER-TASK','subagent_type':'general-purpose','run_in_background':False}) if n<1 else None),'done',{})
plan=helper; B,_=session(['start one'],None,'claude-sonnet-5-6'); last=json.dumps(B[-1]['messages'])
print('a helper with steps of 21,100, 32,100 and 43,100 tokens (sum 96,300) is reported as',re.findall(r'(?:subagent|total)_tokens[^0-9]{0,6}(\d+)',last) or last[-600:])
# 2. six messages with three commands each; "saves" also loads the skill and writes one note in two of them
asks=[f'please do part {i} of the work' for i in range(1,7)]
def work(saves):
    def f(b):
        texts=[i for i,m in enumerate(b['messages']) if m['role']=='user' and 'please do part' in json.dumps(m)]; turn=int(re.findall(r'please do part (\d)',json.dumps(b['messages'][texts[-1]]))[-1]); n=results({'messages':b['messages'][texts[-1]:]})
        todo=[('Bash',{'command':f'echo step {turn}.{i}','description':'x'}) for i in range(3)]
        if saves and turn in (1,3): todo+=([('Skill',{'skill':'self-improve:capture-knowledge'})] if turn==1 else [])+[('Bash',{'command':f"echo 'Part {turn} of the work goes out on Tuesdays' | bash '{sys.argv[1]}/hooks/si.sh' note conventions",'description':'x'})]
        return (todo[n] if n<len(todo) else None),'That part is done.',{}
    return f
for model in ('claude-haiku-5-5','claude-sonnet-5-6','claude-opus-5-6'):
    for name,pl,sv in (('without',None,0),('with, nothing saved',sys.argv[1],0),('with, two notes',sys.argv[1],1)):
        plan=work(sv); B,at=session(asks,pl and os.path.abspath(pl),model); f=B[0]; l=B[-1]; whole=[size(b.get('system'))+size(b.get('tools'))+size(b['messages']) for b in B]
        print(model,'|',name,'| requests',len(B),'| bytes: system',size(f.get('system')),'tools',size(f.get('tools')),'first messages',size(f['messages']),'last messages',size(l['messages']),'| last request',whole[-1],'| all requests',sum(whole),'| cache marks',json.dumps(l).count('cache_control'))
        if '--keep' in sys.argv: Path(f'/tmp/tok/{model}-{name.split(",")[0]}-{sv}.json').write_text(json.dumps([B[0],B[-1]]))
os._exit(0)
