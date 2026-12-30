"""python sifted.py JOB M MR S SR   the check "sifted" of dev/test_page_edit.py once with each of four plugin folders: main, main with the repair of row 161, and both again with the patch of experiment 384.
All are copies in which edits_sift writes the time to a file at each look and when it stops, in the same way. JOB turns the order. See plan.md."""
import json,os,re,subprocess,sys,tempfile
from pathlib import Path
ROOT=Path(__file__).resolve().parents[3]; NAMES=['main','main+161','384','384+161']; ARM=dict(zip(NAMES,(Path(x).resolve() for x in sys.argv[2:6]))); tmp=Path(tempfile.mkdtemp(prefix='sifted-')); n=int(sys.argv[1])
def once(s,a,b): assert s.count(a)==1,a; return s.replace(a,b)
T='printf "%s %s %s {}\\n" "$EPOCHREALTIME" "$SECONDS" "$UNTIL" >> "$SI_TRACE"'
for p in ARM.values():
    f=p/'hooks/lib/page-edit.sh'; s=f.read_bytes().decode()
    i=s.index('edits_sift() {'); head,s=s[:i],s[i:]; s=once(s,'&& { OPEN=$((OPEN + $2 - $1)); return; }\n','&& { '+T.format('stop')+'; OPEN=$((OPEN + $2 - $1)); return; }\n  '+T.format('look')+'\n')
    s=once(s,"  if [[ $out != *'\"deny\"'* ]]; then WAIT+=",'  '+T.format('done')+"\n  if [[ $out != *'\"deny\"'* ]]; then WAIT+="); f.write_bytes((head+s).encode())
t=(ROOT/'dev/test_page_edit.py').read_text(encoding='utf-8')
t=re.sub(r'(?m)^( *)self\.secs = (.*)$',r'\1self.secs = \2; print("SIDE", json.dumps({"start": t, "secs": self.secs}), flush=True)',t,count=1); assert 'SIDE' in t
test=ROOT/'dev/sifted_page_edit.py'; test.write_text(t,encoding='utf-8')
for k in range(4):
    a=NAMES[(n+k*(1 if n//4%2 else 3))%4]; tr=tmp/f'{k}.txt'; tr.write_text(''); e=dict(os.environ,SI_PLUGIN_ROOT=str(ARM[a]),SI_TRACE=tr.as_posix())
    q=subprocess.run([sys.executable,str(test),'-k','sifted'],env=e,capture_output=True,text=True,encoding='utf-8',errors='replace'); o=q.stdout; j=re.search('SIDE (.*)',o); m=re.search(r'(\d+)/(\d+) passed',o)
    if not j or not m: print('RUN',json.dumps({'arm':a,'order':k+1,'broken':(o+q.stderr)[-1500:]}),flush=True); continue
    j=json.loads(j[1]); H=[x.split() for x in tr.read_text().splitlines()]; H=[x for x in H if x[2]=='3']; at=[round(float(x[0].replace(',','.'))-j['start'],2) for x in H if x[3]=='look']
    print('RUN',json.dumps({'arm':a,'order':k+1,'passed':int(m[1]),'of':int(m[2]),'hook_secs':round(j['secs'],2),'looks':len(at),'last_look_begins':at[-1],'whole_seconds_then':[int(x[1]) for x in H if x[3]=='look'][-1],'stopped':sum(x[3]=='stop' for x in H)}),flush=True)
    if m[1]!=m[2]: print(o[-1500:],flush=True)
test.unlink()
