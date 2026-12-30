import json,os,subprocess,tempfile,time,statistics,sys
from pathlib import Path
P={'old':sys.argv[1],'new':sys.argv[2]}
def box():
    h=Path(tempfile.mkdtemp(dir=os.environ['TMPDIR_'])); (h/'work').mkdir(); (h/'.claude/self-improve').mkdir(parents=True); (h/'.claude/self-improve/settings.md').write_text('mode: ask\n'); return h
H={k:box() for k in P}
def run(k,text):
    e={'PATH':os.environ['PATH'],'HOME':str(H[k]),'CLAUDE_PLUGIN_ROOT':P[k]}; i=json.dumps({'session_id':'s-1','cwd':str(H[k]/'work'),'hook_event_name':'UserPromptSubmit','prompt':text})
    t=time.perf_counter(); subprocess.run(['bash',P[k]+'/hooks/si.sh','prompt'],input=i,text=True,capture_output=True,env=e,cwd=H[k]/'work'); return (time.perf_counter()-t)*1000
for name,text in (('short','run the tests please'),('30,000 characters','please look at this log line and tell me why. '*652)):
    T={'old':[],'new':[]}
    for n in range(61):
        for k in (('old','new') if n%2 else ('new','old')):
            x=run(k,text)
            if n: T[k].append(x)
    o,w=(statistics.median(T[k]) for k in ('old','new')); print(f'{name}: old {o:.1f} ms, new {w:.1f} ms, {w-o:+.1f} (at most +3)')
