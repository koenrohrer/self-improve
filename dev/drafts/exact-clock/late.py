"""python late.py PLUGIN NAME   the worst moment for the hook's five seconds: a list of 25 and one of 12 pasted edits, each with two secrets, and the look at the last one held back until just before the limit.
That look finds a secret, so the note command runs behind it. The hook is started with the command from hooks.json, as Claude Code does, and its whole time is taken. PLUGIN is copied; the copy waits and writes down when. With a third word nothing is held back: the hook as it is, also of a version without the change. No browser."""
import json,os,re,shutil,subprocess,sys,tempfile,time
from pathlib import Path
src,name=Path(sys.argv[1]).resolve(),sys.argv[2]; natural=len(sys.argv)>3; BASH=os.environ.get('TEST_BASH',r'C:\Program Files\Git\bin\bash.exe') if os.name=='nt' else '/bin/bash'
T=Path(tempfile.mkdtemp(prefix='late-')); P=T/'plugin'; shutil.copytree(src,P); f=P/'hooks/lib/page-edit.sh'; s=f.read_bytes().decode()
def once(s,a,b):
    if natural: return s
    assert s.count(a)==1,a; return s.replace(a,b)
s=once(s,'  local i l json="" out lines=()\n','''  local i l json="" out lines=() x_
  if [ "$1" -gt 0 ] && [ $(($2 - $1)) = 1 ] && [ "$2" = "${#TODO[@]}" ]; then
    x_=$((UNTIL * 1000 - 30000 + BEGAN - ${EPOCHREALTIME//[!0-9]/})); [ "$x_" -lt 200000 ] || sleep "0.$(printf %06d $((x_ % 1000000 - (x_ > 1000000 ? 0 : 120000) )))"
    while [ ${EPOCHREALTIME//[!0-9]/} -lt $((UNTIL * 1000 - 30000 + BEGAN)) ]; do :; done
    printf '%s last %s %s\\n' "$EPOCHREALTIME" "$UNTIL" "$((${EPOCHREALTIME//[!0-9]/} - BEGAN))" >> "$SI_TRACE"
  fi
''')
s=once(s,'edits_late "$UNTIL" && { OPEN=','edits_late "$UNTIL" && { printf \'%s stop %s\\n\' "$EPOCHREALTIME" "$1 $2" >> "$SI_TRACE"; OPEN='); f.write_bytes(s.encode())
hook=json.loads((P/'hooks/hooks.json').read_text(encoding='utf-8'))['hooks']['UserPromptSubmit'][0]['hooks'][0]; pw='password: hunter2Xk9#qLw82'
def you(t): return f'- {t} (2026-11, told by user)'
for kind,n in (('long',25),('short',12)):
    H=T/kind; c=H/'.claude'; repo=T/f'work-{kind}'; repo.mkdir(); [(c/d).mkdir(parents=True) for d in ('rules','self-improve')]; (c/'self-improve/settings.md').write_text('mode: auto\ncap: 30\npage_refresh: on\nsecret_guard: on\nloaded_notes: 0\n')
    note=c/'rules/tool.md'; old=[you(f'note {i}') for i in range(n-1)]+[you('old '+pw)]; note.write_bytes('\n'.join(['<!-- managed by self-improve -->','# tool','',*old,'']).encode())
    e={k:v for k,v in os.environ.items() if not k.startswith('CLAUDE')}; e.update(HOME=str(H),USERPROFILE=str(H),CLAUDE_PLUGIN_ROOT=P.as_posix(),SELF_IMPROVE_TODAY='2026-12-08',SI_TRACE=(T/f'{kind}.txt').as_posix(),LANG='en_US.UTF-8')
    subprocess.run([BASH,(P/'hooks/si.sh').as_posix(),'page',str(repo)],cwd=repo,env=e,capture_output=True); key=(c/'self-improve/page.key').read_text().strip(); at=note.as_posix() if os.name=='nt' else str(note)
    x=''.join(f'#e{i} change {at}\nold {old[i]}\nnew '+(f'new {pw}2' if i==n-3 else f'wording {i}')+'\n' for i in range(n-1))+f'#e{n-1} remove {at}\nold {old[-1]}\n'
    prompt=f'<pasted_content id="7f3a">\nSave these edits from my notes page ({key}):\n{x}End of the edits.\n</pasted_content id="7f3a">'
    j=json.dumps({'session_id':'s1','transcript_path':'/x.jsonl','cwd':str(repo),'permission_mode':'default','hook_event_name':'UserPromptSubmit','prompt':prompt}).encode()
    t=time.time(); q=subprocess.run([BASH,'-c',hook['command']],cwd=repo,env=e,input=j,capture_output=True); secs=time.time()-t; o=q.stdout.decode(errors='replace'); tr=Path(e['SI_TRACE']); L=[l.split() for l in tr.read_text().splitlines()] if tr.exists() else []
    last=[l for l in L if l[1]=='last']; stop=[l for l in L if l[1]=='stop']; print('NATURAL' if natural else 'LATE',json.dumps({'arm':name,'list':kind,'secs':round(secs,2),'limit':hook['timeout'],'last_look_begins':round(float(re.sub('[^0-9]','.',last[-1][0]))-t,2) if last else None,'after_began':round(int(last[-1][3])/1e6,3) if last else None,'stopped':sum(int(l[3])-int(l[2]) for l in stop),'removed':'old password' not in note.read_text(encoding='utf-8'),'saved':note.read_text(encoding='utf-8').count('wording'),'wait':(m:=re.search(r'(\d+) of them did not fit',o)) and int(m[1]),'open':(m:=re.search(r'(\d+) edits are still open',o)) and int(m[1])}),flush=True)
    if 'saves them' not in o: print(o[-800:],q.stderr.decode(errors='replace')[-500:])
shutil.rmtree(T,ignore_errors=True)
