"""into.py of two versions beside each other: into_diff.py OLD NEW SEED N. Tells which harmless commands are newly refused, which writes are no longer, and which kinds still get through."""
import subprocess,sys,os,re,collections
a,b,seed,n=sys.argv[1:5];h=os.path.dirname(os.path.abspath(__file__))
def run(v):
    src=open(h+"/into.py").read().split("print(ver,seed")[0]+"\nimport pickle;sys.stdout.buffer.write(pickle.dumps(rs))"
    import pickle;return pickle.loads(subprocess.run([sys.executable,"-c",src,v,seed,n],capture_output=True).stdout)
A,B=run(a),run(b);clean=lambda c:re.sub(r"/[^ \"']*?in-\w+",'/T',c)
c=collections.Counter((x[0],y[0]) for x,y in zip(A,B))
for k,v in sorted(c.items()): print(v,k[0],"->",k[1])
def show(t,rows):
    print("==",t)
    for r in sorted(rows,key=len)[:14]: print("  ",repr(clean(r)))
show("newly refused, nothing would be lost",[y[1] for x,y in zip(A,B) if x[0]=="let through, nothing lost" and y[0][:7]=="refused"])
show("refused before, lost now",[y[1] for x,y in zip(A,B) if x[0]=="lost and refused" and y[0][:4]=="LOST"])
L=[clean(y[1]) for y in B if y[0][:4]=="LOST"];k=collections.Counter()
for x in L: k["$'...'" if "$'" in x else "path with \\ before the blank" if "a\\ b" in x or "a\\\\ b" in x else "in backticks" if "`" in x else "bash -c, eval or a here-document" if re.search(r"bash|sh -c|eval",x) else "other"]+=1
print(dict(k));show("other, let through",[x for x in L if not("$'" in x or "a\\ b" in x or "a\\\\ b" in x or "`" in x or re.search(r"bash|sh -c|eval",x))])
