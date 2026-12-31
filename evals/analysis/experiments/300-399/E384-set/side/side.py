"""python side.py R V FIRST   the check "sifted" of dev/test_page_edit.py once with plugin R (released) and once with V (with variant.patch); FIRST, r or v, goes first.
Both are copies in which edits_sift writes the time to a file at each step, in the same way. See plan.md."""
import json,os,re,subprocess,sys,tempfile
from pathlib import Path
ROOT=Path(__file__).resolve().parents[4]; ARM={'r':Path(sys.argv[1]).resolve(),'v':Path(sys.argv[2]).resolve()}; tmp=Path(tempfile.mkdtemp(prefix='side-'))
def once(s,a,b): assert s.count(a)==1,a; return s.replace(a,b)
for p in ARM.values():
    f=p/'hooks/lib/page-edit.sh'; s=f.read_bytes().decode()
    a='  local i l json="" out lines=()\n'; T='printf "%s %s %s %s %s\\n" "$EPOCHREALTIME" "$SECONDS" "$UNTIL" "{}" "$1 $2" >> "$SI_TRACE"\n'
    s=once(s,a,a+'  '+T.format('look')); b="  if [[ $out != *'\"deny\"'* ]]; then WAIT+="; s=once(s,b,'  '+T.format('done')+b); f.write_bytes(s.encode())
t=(ROOT/'dev/test_page_edit.py').read_text(encoding='utf-8')
t=re.sub(r'(?m)^( *)self\.secs = (.*)$',r'\1self.secs = \2; print("SIDE", json.dumps({"start": t, "secs": self.secs}), flush=True)',t,count=1); assert 'SIDE' in t
test=ROOT/'dev/side_page_edit.py'; test.write_text(t,encoding='utf-8')
for n,k in enumerate('rv' if sys.argv[3]=='r' else 'vr'):
    tr=tmp/f'{n}.txt'; tr.write_text(''); e=dict(os.environ,SI_PLUGIN_ROOT=str(ARM[k]),SI_TRACE=tr.as_posix())
    o=subprocess.run([sys.executable,str(test),'-k','sifted'],env=e,capture_output=True,text=True,encoding='utf-8',errors='replace').stdout
    j=json.loads(re.search('SIDE (.*)',o)[1]); L=[x.split() for x in tr.read_text().splitlines()]; hook=[x for x in L if x[2]=='3']; at=lambda x: round(float(x[0].replace(',','.'))-j['start'],2)
    stop=[x for x in hook if x[3]=='look' and x[4]!='0' and int(x[1])>=3]; done=[x for x in hook if x[3]=='done']; m=re.search(r'(\d+)/(\d+) passed',o)
    print('RUN',json.dumps({'arm':k,'order':n+1,'passed':int(m[1]),'of':int(m[2]),'hook_secs':round(j['secs'],2),'looks_done':len(done),'first_look_at':at(hook[0]),'last_look_done_at':at(done[-1]),'whole_seconds_at_last_look':max(int(x[1]) for x in hook if x[3]=='look'),'edits_not_reached':sum(int(x[5])-int(x[4]) for x in stop)}),flush=True)
    if m[1]!=m[2]: print(o[-1500:],flush=True)
test.unlink()
