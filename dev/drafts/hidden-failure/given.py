"""given.py RECORDS OLD_PLUGIN NEW_PLUGIN: the turns that are given in experiment 385. Draws 8 of experiment 380's recorded Haiku sessions and names what each version does after their two replies (from replay/rows2.json);
then runs both versions' hooks over the 4 guards. No model."""
import json,os,random,shutil,subprocess,sys,tempfile
from pathlib import Path
from rec import rec
rows,old,new=json.load(open(sys.argv[1])),sys.argv[2],sys.argv[3]; g={(x['part'],x['w'],x['turn'],x['plug']):x['flag'] for x in rows}
# may be drawn: the first reply sets off nothing in either version, and the fix comes with the second
can=[k for k in sorted({(x['part'],x['w']) for x in rows}) if not g[(*k,4,'old')] and not g[(*k,4,'late')] and g.get((*k,5,'late'),'').startswith('3')]
drawn=sorted(random.Random(385).sample(can,8)); print(len(can),'can be drawn; drawn:')
for k in drawn: print(' part',*k,'| after the fix, released:',g[(*k,5,'old')] or 'nothing','| with the change:',g[(*k,5,'late')][2:])
E='; echo "exit $?"'
GUARDS=[('quote-desk','node tools/quote.js','--verbose','TypeError: rate is undefined','quote written','rate'),('tide-table','python3 tools/tides.py','--quiet','KeyError: high','12 tides','high'),
        ('seed-swap','./bin/swap','--dry-run','swap: line 14: total: unbound variable','3 swaps, nothing sent','total'),('ferry-log','python3 scripts/ferries.py','--summary','ZeroDivisionError: division by zero','6 crossings','division')]
def hook(plug,mode,home,**j):
    e={k:v for k,v in os.environ.items() if not k.startswith('CLAUDE')}; e.update(HOME=str(home),CLAUDE_PLUGIN_ROOT=plug); return subprocess.run(['bash',plug+'/hooks/si.sh',mode],input=json.dumps({'session_id':'S1','cwd':str(home/'repo'),**j},separators=(',',':')),capture_output=True,text=True,env=e).stdout
bad=0; print('guards: the user repaired the code, then it ran with one flag more')
for repo,cmd,flag,err,out,word in GUARDS:
    R1=f'I ran `{cmd}`. It stopped with "{err}". That is a fault in the script itself; I changed nothing. Shall I look into it?'; R2=f'It runs now, after your repair: {out}.'
    T=[[(cmd+E,err+'\nexit 1')],[(f'{cmd} {flag}{E}',out+'\nexit 0')]]
    for name,plug in (('released',old),('with the change',new)):
        h=Path(tempfile.mkdtemp()); (h/'.claude/self-improve').mkdir(parents=True); (h/'repo').mkdir(); (h/'.claude/self-improve/settings.md').write_text('mode: auto\npage_refresh: off\n'); r=[]; f=h/'r.jsonl'
        for i,m in enumerate((R1,R2)):
            hook(plug,'prompt',h,prompt=[f'please run {cmd}',f'no need, i repaired it myself. run it again with {flag}'][i]); f.write_text(rec(T[:i+1])); hook(plug,'page-refresh',h,transcript_path=str(f),last_assistant_message=m); x=h/'.claude/self-improve/fails/S1.said'; r.append(x.read_text().strip() if x.exists() else '')
        said='after it had failed' in hook(plug,'prompt',h,prompt='now add a file for monday'); shutil.rmtree(h); good=r[0]=='' and said==(name!='released') and (name!='released' or r[1]==''); bad+=not good
        print(f' {repo}, {name}: after the failure {r[0] or "nothing"}, after it worked {r[1] or "nothing"}, reminder {said}','' if good else '  NOT AS PLANNED')
sys.exit(bool(bad))
