import json,re
from pathlib import Path
from collect import *
SRC=[('1','readme-numbers-part1/numbers-worlds'),('2','readme-numbers-part2/numbers2-worlds'),('385','experiment-385-worlds/r385')]
STOP=set("""the a an and or of to in on for with is are be it its this that these those user users every each any all one only not no when then from by as at into so also has have had must need needs before after both same our we us they them their always never new
file files repo project line lines set run runs start starts reply replies sums sum which where what who whose than such between because since says say uses use used gets get goes go put puts written write writes named name names adds add added
mostly reads read reading like e.g i you your my me if other but does do done stands stand under per there here""".split())
norm=lambda s:re.sub(r"[^a-z0-9_./$<>=-]+"," ",s.lower())
stem=lambda t:re.sub(r"(ing|ed|es|s|ly)$","",t) if len(t)>4 and t.isalpha() else t
toks=lambda s:[stem(t.strip(".-/=<>")) for t in re.split(r"[ =:]",norm(s)) if t.strip(".-/=<>") and t.strip(".-/=<>") not in STOP]
def rows():
    for tag,root in SRC:
        root=Path(root)
        for w,r in worlds(root):
            U=users(root,w)
            if tag=='385':
                k=json.loads((root/'kits.json').read_text())[r['kit']]['messages']; U={(1,i+1):x for i,x in enumerate(k)}
            last=max(n*100+t for n,t in U)
            for n,t,place,text,mark,rest,old in notes(root,w):
                if tag=='385' and n*100+t!=last: continue
                told=[u for (a,b),u in U.items() if (a,b)<=(n,t)]; have=set(x for u in told for x in toks(u)); T=toks(text)
                miss=[x for x in T if x not in have and not any(x in h or h in x for h in have if len(h)>3 and len(x)>3)]
                yield dict(src=tag,w=w,model=r['model'],kit=r['kit'],n=n,t=t,place=place,text=text,mark=mark,rest=rest,old=old,miss=miss,share=1-len(miss)/max(1,len(T)),msg=U.get((n,t),''))
if __name__=='__main__':
    R=list(rows()); json.dump(R,open('rows.json','w'),indent=0); import collections
    c=collections.Counter((r['src'],r['model'],r['mark']) for r in R); print(sorted(c.items()),len(R))
    T=[r for r in R if r['mark']=='told by user']; print('told',len(T),collections.Counter(int(r['share']*10) for r in T))
