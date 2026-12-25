import sys,time,json,subprocess,os,random
R=os.getcwd().replace('\\','/')
src=open(R+'/dev/drafts/guard-limit/probe.py').read(); rnd=random.Random(4)
i=src.index('WORDS ='); j=src.index('def key()'); exec(src[i:j]); i=src.index('def ordinary'); j=src.index('def say'); exec(src[i:j])
t=ordinary(200000); q=json.dumps({"session_id":"s","tool_name":"Write","tool_input":{"file_path":os.path.expanduser("~/.claude/rules/x.md"),"content":t}}).encode()
bash=r"C:\Program Files\Git\bin\bash.exe" if os.name=='nt' else '/bin/bash'
for name,e in (("as it is",{}),("LC_ALL=C",{"LC_ALL":"C"}),("LC_ALL=C.UTF-8",{"LC_ALL":"C.UTF-8"}),("LANG=en_US.UTF-8",{"LANG":"en_US.UTF-8"})):
    s=[]
    for _ in range(2):
        a=time.time(); p=subprocess.run([bash,sys.argv[1]+"/plugin/hooks/secret-guard.sh"],input=q,capture_output=True,env={**os.environ,**e}); s.append(round(time.time()-a,2))
    print(name,s,p.stdout[:80],flush=True)
import re,collections
PS="+@$EPOCHREALTIME@${FUNCNAME[0]:-main}:$LINENO@ "
p=subprocess.run([bash,"-c","PS4='"+PS+"'; set -x; . '"+sys.argv[1]+"/plugin/hooks/secret-guard.sh'"],input=q,capture_output=True)
last=None;c=collections.Counter();k=collections.Counter()
for m in re.finditer(rb"\+@(\d+\.\d+)@([^@]*)@",p.stderr):
    t=float(m[1])
    if last: c[last[1]]+=t-last[0]; k[last[1]]+=1
    last=(t,m[2].decode())
print("traced",round(sum(c.values()),2))
for a,b in c.most_common(22): print(round(b,2),k[a],a)
