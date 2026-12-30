"""leak.py PLUGIN SEED [N]: made-up commands with a made-up secret phrase wherever the shell takes a value: before the program, in a launcher's option, quoted in six ways, after it, in a comment, in a here-document.
Each fails once and then works with one flag more. What found_fix writes may only be the program's own name. bash itself checks that each command can be read."""
import json,random,re,subprocess,sys,tempfile
from pathlib import Path
from noise import rec
plug,seed,N=sys.argv[1],int(sys.argv[2]),int(sys.argv[3]) if len(sys.argv)>3 else 2000; R=random.Random(seed); pick=R.choice
WORDS='maple otter lantern mapleotter42 fennel pewter quartz7 do git deploy.key a/b/thistle'.split(); JOIN=[' ',' ',' ','; ',' && ',' | ','\n','  ','=',' ./','#',' --',' "',"' ",' $? ',' ` ',' \\ ']
PROG=[('./open.sh','open.sh'),('deploy','deploy'),('tools/count.py','count.py'),('unlock','unlock'),('vault','vault')]
def phrase(): return ''.join(pick(WORDS)+pick(JOIN) for _ in range(R.randint(1,3)))+pick(WORDS)
def q(p):
    k=R.randrange(7); s="'"+p.replace("'","'\\''")+"'"
    if k<2: return s
    if k<4: return '"'+re.sub(r'(["\\`])',r'\\\1',p).replace('$?','$x')+'"'
    if k==4: return re.sub(r'([^A-Za-z0-9_./\n-])',r'\\\1',p.replace('\n',' '))
    if k==5: return '"$(printf %s '+s+')"'
    return pick(['$(printf %s '+s+')','`printf %s '+pick(WORDS)+' '+pick(WORDS)+'`',"$'"+p.replace('\\','').replace("'",'')+"'",s+'"'+pick(WORDS)+' x"'])
def one():
    prog,name=pick(PROG); pre=''.join(f'{pick(["STORE_PHRASE","TOKEN","A"])}={q(phrase()) if R.random()<.8 else pick(WORDS)} ' for _ in range(R.choice([0,0,1,1,2])))
    run=pick(['','','','npx ','uv run ','sudo ','env ','bash ','time ']); opt=pick(['','','--phrase '+pick([pick(WORDS),q(phrase())])+' ','-p '+pick(WORDS)+' ']) if run else ''
    arg=''.join(' '+pick(['--key ','--key=','',''])+pick([pick(WORDS),q(phrase())]) for _ in range(R.choice([0,1,1,2])))
    return pick(['','','','cd /r && ','# '+phrase().replace('\n',' ')+'\n',"cat <<'X' >/dev/null\n"+phrase()+'\nX\n','echo '+q(phrase())+'; '])+pre+run+opt+prog+arg,name,bool(pre or opt or arg)
D=Path(tempfile.mkdtemp()); want={}; names={n for _,n in PROG}
for i in range(N):
    while True:
        c,name,_=one()
        if subprocess.run(['bash','-n'],input=c,capture_output=True,text=True).returncode==0: break
    e=pick(['; echo "exit $?"','; echo "rc=$?"']); l=e.split('"')[1]
    (D/f'{i:05}').write_text(rec([[(c+e,'no store\n'+l.replace('$?','1'))],[(c+' --all'+e,'fine\n'+l.replace('$?','0'))]])); want[f'{i:05}']=(name,c)
o=subprocess.run(['bash','-c','. "$1/hooks/lib/turn.sh"; for f in "$2"/*; do found_fix "$f" | sed "s|^|${f##*/} |"; done','-',plug,str(D)],capture_output=True,text=True); print(o.stderr[:500],end='')
bad=0; said=0
for l in o.stdout.splitlines():
    k,x=l.split(' ',1); said+=1
    if x!=want[k][0]: bad+=1; print('WRITES',repr(x),'for',repr(want[k][1])) if bad<9 else 0
print(f'{bad} of {N} write anything but the program; a name comes out for {said}'); sys.exit(bool(bad))
