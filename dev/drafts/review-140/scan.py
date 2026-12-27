# value positions around the 40-line border, old and new --scan
import subprocess,os,random,itertools
R=random.Random(5);RV=os.environ["RV"];BASH=os.environ.get("TEST_BASH","bash");d=RV+"/scan";os.makedirs(d,exist_ok=True)
V="Zq7"+"".join(R.choice("abcdefghjkmnpqrstuvwxyzABCDEFGHJKLMNP23456789") for _ in range(24))
G="gh"+"p_"+"".join(R.choice("abcdefghjkmnpqrstuvwxyzABCDEFGHJKLMNP23456789") for _ in range(36))
forms={"next":["password:",V],"blank":["password:","",V],"two blank":["password:","","",V],"list":["The password of the console:","- "+V],"yaml":["token: |","  "+V],"key":[G],"same":["password: "+V],
"quote":['password: "',V+'"'],"name-is":["The password is",V],"pem":["-----BEGIN RSA "+"PRIVATE KEY-----"]+["MIIEowIBAAKCAQEA"+V+V[:20]]*3}
def scan(ver,files):
    return subprocess.run([BASH,RV+f"/{ver}/plugin/hooks/secret-guard.sh","--scan",*files],capture_output=True,text=True,env=dict(os.environ,HOME=RV))
import json
def write(text):
    o=subprocess.run([BASH,RV+"/new/plugin/hooks/secret-guard.sh"],input=json.dumps({"tool_name":"Write","tool_input":{"file_path":"/home/kr/.claude/rules/x.md","content":text}}),capture_output=True,text=True,env=dict(os.environ,HOME=RV)).stdout
    return '"deny"' in o
for name,ls in forms.items():
    row=[]
    w=write("\n".join(ls)+"\n")
    for pos in (0,1,37,38,39,40,41,78,79,80,81,119):
        for tail in (0,60):
            f=f"{d}/f.md";open(f,"w",newline="\n").write("\n".join([f"line {i} is plain" for i in range(pos)]+ls+["more plain words"]*tail)+("\n" if tail else ""))
            o,n=scan("old",[f]),scan("new",[f]);row.append((pos,tail,"places" in o.stdout,"places" in n.stdout,n.stderr))
    print(name,"write refused:",w,"| old misses",[r[:2] for r in row if not r[2]],"| new misses",[r[:2] for r in row if not r[3]],{r[4] for r in row}-{""})
# file forms
for nm,b in (("empty",b""),("zeros only",b"\0"*50),("zero before key",b"abc\0def "+G.encode()+b"\n"),("no newline",G.encode()),("blank",b"\n\n"),("crlf",b"password:\r\n"+V.encode()+b"\r\n"),("crlf at 40",b"plain\r\n"*39+b"password:\r\n"+V.encode()+b"\r\n")):
    f=f"{d}/g.md";open(f,"wb").write(b)
    for v in("old","new"): r=scan(v,[f]);print(nm,v,repr(r.stdout[-130:].replace(V,"V")),r.stderr[:100])
