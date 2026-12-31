import json,re,sys
from pathlib import Path
R=re.compile(r"^- (.*) \((20\d\d-\d\d), (told by user|found by Claude)(.*)\)\s*$")
def lines(s):
    out={}
    for p in s.rglob("*.md"):
        r=p.relative_to(s).as_posix()
        if re.match(r"home/\.claude/(rules|self-improve/notes)/|work/[^/]+/CLAUDE\.local\.md$",r):
            for l in p.read_text(errors="replace").splitlines():
                m=R.match(l)
                if m: out.setdefault((r,m[1]),(m[3],m[4]))
    return out
def worlds(root):
    m=json.loads((root/"map.json").read_text())
    for w in sorted(m):
        if not (root/w/"snaps").is_dir(): continue
        yield w,m[w]
def order(p): a,b=re.match(r"S(\d+)-(\d+)",p.name).groups(); return int(a),int(b)
def notes(root,w):
    d=root/w; prev={}
    for s in sorted((d/"snaps").glob("S*-*"),key=order):
        cur=lines(s); n,t=order(s)
        for k,v in cur.items():
            if k not in prev or prev[k][0]!=v[0]: yield n,t,k[0],k[1],v[0],v[1],prev.get(k)
        prev={**prev,**cur}
def users(root,w):
    out={}
    for f in (root/w/"turns").glob("S*-*.md"):
        n,t=order(f); u=re.findall(r"(?ms)^<user-message>\n(.*?)\n</user-message>",f.read_text())
        out[(n,t)]=u[-1] if u else ''
    return out
if __name__=='__main__':
    import collections
    for root in map(Path,sys.argv[1:]):
        c=collections.Counter(); ws=collections.Counter()
        for w,r in worlds(root):
            ws[r['model'],r.get('arm'),r.get('cell')]+=1
            for x in notes(root,w): c[r['model'],x[4],'S%d'%x[0]]+=1
        print(root,dict(ws)); print('  ',sorted(c.items()))
