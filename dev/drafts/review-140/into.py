"""Ask mode and a > into a CLAUDE.local.md (362): made-up commands are really run in a throwaway folder, and what happened to the told line is compared with what the hook said beforehand.
into.py old|new SEED N"""
import sys,os,random,json,subprocess,tempfile,shutil,collections
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor
RV=os.environ["RV"];ver,seed,N=sys.argv[1],int(sys.argv[2]),int(sys.argv[3]);P=f"{RV}/{ver}/plugin"
LINE="- Deploys need the VPN (2026-12, told by user)\n"
def make(R,d):
    f=f"{d}/CLAUDE.local.md"
    path=R.choice([f'"{f}"',f"'{f}'",f'"{d}"/CLAUDE.local.md',f"'{d}/'CLAUDE.local.md",f.replace(" ","\\ "),'"$PWD/CLAUDE.local.md"','CLAUDE.local.md','"CLAUDE.local.md"','"./CLAUDE.local.md"',f'"{f}".bak',f'"{d}/x CLAUDE.local.md"'])
    red=R.choice([">",">","> ",">| ","1> ","2> ",">> ",">>","&> ","< ","<> "])
    core=R.choice([f"echo hi {red}{path}",f"{red}{path} echo hi",f"{{ echo a; echo b; }} {red}{path}",f"(echo a) {red}{path}",f"printf '%s' \"it's\" {red}{path}",f"cat a.txt {red}{path}",f"x=$(echo hi {red}{path})",f'echo "$(echo hi {red}{path})"',f"echo `echo hi {red}{path}`"])
    def quoted(c):      # the same as mere text
        return R.choice(["echo "+repr(c) if "'" not in c else "true '"+c.replace("'","'\\''")+"'",f"# {c}","cat <<'EOF'\n"+c+"\nEOF","cat <<EOF > o.txt\nx\n"+c.replace("$(","(").replace("`","")+"\nEOF","cat > n.txt <<-'END'\n\t"+c+"\n\tEND",'echo "'+c.replace("\\","\\\\").replace('"','\\"').replace("$","\\$").replace("`","\\`")+'"'])
    def shell(c):
        return R.choice(["bash -c '"+c.replace("'","'\\''")+"'","bash <<'EOF'\n"+c+"\nEOF","sh -c "+'"'+c.replace("\\","\\\\").replace('"','\\"').replace("$","\\$").replace("`","\\`")+'"',"eval '"+c.replace("'","'\\''")+"'"])
    k=R.random();c=core if k<.45 else quoted(core) if k<.75 else shell(core)
    pre=R.choice(["","","echo \"don't\"; ","# it's fine\n","echo a#b; ","echo \"a > b\" 'c (d'; ","x=\"$(echo \")\")\"; ","cat <<'Q' >/dev/null\nit's \"odd\nQ\n","case a in a) true;; esac; ","echo $((1<<2)); ","echo ${#PWD}; ","arr=(1 2); echo ${arr[0]}; ","echo $'it\\'s'; ","echo \\\" ; "]);post=R.choice([""," ; echo done"," && true","\necho 'later'"," # note"])
    if c.startswith("#") or "\nE" in c: post="" if post!="\necho 'later'" else post
    return pre+c+post
def world(i):
    R=random.Random(seed*7919+i);t=Path(tempfile.mkdtemp(prefix="in-",dir=RV));h=t/"home";d=t/"a b"/"proj";d.mkdir(parents=True);(h/".claude/self-improve").mkdir(parents=True);(h/".claude/self-improve/settings.md").write_text("mode: ask\n");f=d/"CLAUDE.local.md";f.write_text(LINE);(d/"a.txt").write_text("a\n")
    c=make(R,d);e={"PATH":os.environ["PATH"],"HOME":str(h),"CLAUDE_PLUGIN_ROOT":P,"LANG":"en_US.UTF-8"}
    r=subprocess.run(["bash",P+"/hooks/secret-guard.sh"],input=json.dumps({"session_id":"s-1","cwd":str(d),"hook_event_name":"PreToolUse","tool_name":"Bash","tool_input":{"command":c}}).encode(),capture_output=True,cwd=d,env=e);no=b'"deny"' in r.stdout
    q=subprocess.run(["bash","-c",c],cwd=d,env={"PATH":os.environ["PATH"],"HOME":str(h)},capture_output=True,timeout=20);lost=not f.exists() or LINE not in f.read_text();syn=b"syntax error" in q.stderr or b"unexpected" in q.stderr
    shutil.rmtree(t)
    return ("broken test command" if syn else "lost and refused" if lost and no else "LOST, let through" if lost else "refused, nothing would be lost" if no else "let through, nothing lost"),c,r.stderr.decode()[:200]
with ThreadPoolExecutor(4) as ex: rs=list(ex.map(world,range(N)))
print(ver,seed,collections.Counter(r[0] for r in rs),"stderr:",sum(bool(r[2]) for r in rs));s=collections.Counter()
for r in sorted(rs,key=lambda r:len(r[1])):
    s[r[0]]+=1
    if r[0][:4] in("LOST","refu") and s[r[0]]<=int(os.environ.get("SHOW","12")): print("--",r[0],"\n  ",r[1])
