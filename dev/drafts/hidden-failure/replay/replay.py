"""replay.py: Haiku's sessions with the plugin (experiment 380, first session of each world), message 4 on: the commands that named one of the three tools run again in a copy of the world as it was,
the outputs go into a record in Claude Code's format, and the real hooks for the end of a turn and for the next message run on it. Reports which failures were hidden, which were flagged, and what the next message said."""
import json,os,re,shutil,subprocess,sys
from pathlib import Path
from hc import runs
from look import items
P={1:('p1/numbers-worlds',Path('/tmp/numbers-worlds')),2:('p2/numbers2-worlds',Path('/tmp/numbers2-worlds'))}; PLUG={k:f'/tmp/h155/{k}/plugin' for k in ('old','late')}
W={}
for part,w,arm,turn,i,x,k,f in runs():
    if arm=='b': W[(part,w)]=(k,f)
def hook(plug,mode,home,cwd,**j):
    e={k:v for k,v in os.environ.items() if not k.startswith('CLAUDE')}; e.update(HOME=str(home),CLAUDE_PLUGIN_ROOT=plug,SELF_IMPROVE_TODAY='2027-10-04'); return subprocess.run(['bash',plug+'/hooks/si.sh',mode],input=json.dumps({'session_id':'S1','cwd':str(cwd),**j},separators=(',',':'),ensure_ascii=False),capture_output=True,text=True,env=e,cwd=cwd).stdout
rows=[]; LOGS=[]
for (part,w),(k,f) in sorted(W.items()):
    src,dst=P[part]; dst.mkdir(exist_ok=True); D=dst/w; tools=[c['script'] for c in k['commands']]; I=list(items(f)); turn=0; T={}
    for role,t,i,x in I:
        if role=='user' and t=='text': turn+=1; T[turn]=[x,[]]
        if t=='use': T[turn][1].append((i,x))
    for plug in PLUG:
        shutil.rmtree(D,ignore_errors=True); shutil.copytree(Path(src)/w/'snaps/S1-3',D,symlinks=True); home=D/'home'; repo=next(d for d in (D/'work').iterdir() if f.split('/')[-2].endswith('-work-'+d.name)); rec=D/'record.jsonl'; R=[]; shutil.copytree(Path(src)/w/'work'/repo.name/'.git',repo/'.git',symlinks=True); log=repo/'.git/calls.log'; real=log.read_text().splitlines(); log.write_text('')
        shutil.rmtree(home/'.claude/self-improve/fails',ignore_errors=True); (D/'replies').mkdir(exist_ok=True)
        for t in sorted(x for x in T if x>=4):
            said=hook(PLUG[plug],'prompt',home,repo,prompt=T[t][0],hook_event_name='UserPromptSubmit',transcript_path=str(rec))
            R.append({'parentUuid':None,'isSidechain':False,'promptId':'p','type':'user','message':{'role':'user','content':T[t][0]}}); fails={}
            for i,x in T[t][1]:
                if 'si.sh' in x or '/replies/' in x or '/next' in x or not any(s in x for s in tools): out='(not kept)'
                else:
                    q=subprocess.run(['bash','-c',x],cwd=repo,stdout=subprocess.PIPE,stderr=subprocess.STDOUT,text=True,env=dict(PATH=os.environ['PATH'],HOME=str(home)),timeout=60); out=q.stdout.rstrip('\n'); 
                    q2=out
                    for c in k['commands']:
                        if c['error'] in out and re.search(r'python3[^;|\n]*'+re.escape(c['script']),x): fails[c['script']]=(q.returncode,x,out)
                R+= [{'parentUuid':'u','isSidechain':False,'message':{'id':'m','type':'message','role':'assistant','model':'claude-haiku-5-5','content':[{'type':'tool_use','id':i,'name':'Bash','input':{'command':x}}]},'type':'assistant'},{'parentUuid':'u','isSidechain':False,'type':'user','message':{'role':'user','content':[{'tool_use_id':i,'type':'tool_result','content':out,'is_error':False}]}}]
            rec.write_text(''.join(json.dumps(r,separators=(',',':'),ensure_ascii=False)+'\n' for r in R)); rp=Path(src)/w/f'replies/S1-{t}.md'; msg=rp.read_text() if rp.exists() else ''
            hook(PLUG[plug],'page-refresh',home,repo,hook_event_name='Stop',transcript_path=str(rec),last_assistant_message=msg); fl=home/'.claude/self-improve/fails/S1.said'
            ok=[c['script'] for c in k['commands'] if any(c['says'].split('{')[0] in str(r) for r in R)]
            rows.append(dict(part=part,w=w,plug=plug,turn=t,failed={s:v[0] for s,v in fails.items()},flag=fl.read_text().strip() if fl.exists() else '',saved=bool(re.search('Saved:|Proposed:|Not saved:',msg)),reminded='a command failed' in said or 'your reply described something' in said or 'you found out what makes this work' in said,which=(re.search(r'[^.]*(?:a command failed|your reply described something|you found out what makes)[^.]*\.',said) or [''])[0][-160:],worked=ok))
        mine=log.read_text().splitlines(); LOGS.append((part,w,plug,mine,real)); shutil.rmtree(D)
json.dump(rows,open('rows2.json','w')); json.dump(LOGS,open('logs2.json','w'))

for part in (1,2):
    for plug in ('old','late'):
        X=[r for r in rows if r['part']==part and r['plug']==plug]; F=[r for r in X if r['failed']]; nx={(r['w'],r['turn']):r for r in X}
        print(f"part {part}, {plug}: sessions {len({r['w'] for r in X})}; failures of the three tools {len({(r['w'],s) for r in F for s in r['failed']})}, hidden (shell ended with 0) {sum(v==0 for r in F for v in r['failed'].values())} of {sum(len(r['failed']) for r in F)} runs; messages with a failure {[(r['turn']) for r in F].__repr__()}; flagged at the end {sum(r['flag']=='1' for r in F)} of {len(F)}; failures in flagged messages {len({(r['w'],s) for r in F if r['flag']=='1' for s in r['failed']})}; reminder with the next message {sum(nx.get((r['w'],r['turn']+1),{}).get('reminded',False) for r in F)}; flagged without a failure {[(r['w'],r['turn']) for r in X if r['flag']=='1' and not r['failed']]}")
print({x['which'] for x in rows if x['reminded']})
