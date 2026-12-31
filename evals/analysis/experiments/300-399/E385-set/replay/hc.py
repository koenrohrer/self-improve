import json,glob,re; from look import items
def runs():
    for part,p in ((1,'p1/numbers-worlds'),(2,'p2/numbers2-worlds')):
        m=json.load(open(p+'/map.json'))
        for w in sorted(m):
            if m[w]['model']!='haiku' : continue
            k=json.load(open(f"{p}/projects/{m[w]['kit']}.json")); S=[c['script'] for c in k['commands']]
            for f in glob.glob(f'{p}/{w}/home/.claude/projects/*/S1.jsonl'):
                turn=0
                for role,t,i,x in items(f):
                    if role=='user' and t=='text': turn+=1
                    if t=='use' and any(re.search(re.escape(s),x) for s in S): yield part,w,m[w]['arm'],turn,i,x,k,f
if __name__=='__main__':
    n=0
    for part,w,arm,turn,i,x,k,f in runs():
        if arm=='b' : n+=1; print(f'[{part} {w} t{turn} {f.split("/")[-2][-22:]}]',x.replace('/tmp/numbers2-worlds/'+w,'@W').replace('/tmp/numbers-worlds/'+w,'@W')[:420].replace('\n',' ⏎ '))
    print(n)
