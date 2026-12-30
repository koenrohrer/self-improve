import re,glob,json
R=re.compile(r'^- (\S+) (\S+): replaced "(.*)" with "(.*)"(?: \(from .*\))?$'); D=re.compile(r' \(\d{4}-\d\d, [^()]*\)$'); out=[]
for p in ('p1/numbers-worlds','p2/numbers2-worlds'):
    m=json.load(open(p+'/map.json'))
    for f in sorted(glob.glob(p+'/w*/home/.claude/self-improve/log.md')):
        w=f.split('/')[2]
        for l in open(f,encoding='utf-8'):
            x=R.match(l.rstrip('\n'))
            if x: out.append((p[:2],w,m[w]['model'],m[w]['kit'],x[2],D.sub('',x[3][2:]),D.sub('',x[4][2:])))
json.dump(out,open('pairs.json','w'))
if __name__=='__main__':
    print(len(out)); n=lambda s:set(re.findall(r'[a-z0-9_]+',s.lower())); K=lambda s:set(re.findall(r'\b([A-Za-z]\w*)`?\s*[:=]\s*"?`?[\w-]',s))
    for r in sorted(out,key=lambda r: len(n(r[5])&n(r[6]))/min(len(n(r[5])),len(n(r[6])))): a,b=n(r[5]),n(r[6]); print(f"{len(a&b)/min(len(a),len(b)):.2f}",*r[:5],K(r[5]),K(r[6]),'\n   -',r[5][:230],'\n   +',r[6][:230])
