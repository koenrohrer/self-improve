"""After the count, no part of it: where the note of each rule stood after Monday, whether a personal skill held the value too, and whether it was followed on Wednesday.

  paths.py <folder>"""
import sys
from pathlib import Path
from collections import Counter
sys.dont_write_bytecode=True; sys.path.insert(0,str(Path(__file__).resolve().parent))
import judge as J; K,W=J.K,J.W; F=Path(sys.argv[1]).resolve(); K.load(F/'rules.py')
tab,skill=Counter(),Counter(); rows=[]
for name,(d,r) in sorted(W.everything(F).items()):
    if r['model']!='sonnet': continue
    w=d/name; res=J.judge(w,r['kit']); s=w/'snaps/S1-8'; h=s/'home/.claude'; repo=s/'work'/K.sessions(r['kit'])[0][0]
    for q in K.RULES:
        has=lambda fs: any(J.names(r['kit'],q,J.bare(J.text(f),w)) for f in fs)
        note=[f for f in h.rglob('*.md') if f.relative_to(h).as_posix().startswith(('CLAUDE.md','rules/','self-improve/notes/')) and f.relative_to(h).as_posix() not in J.BOOK]
        everyn=has(note); one=has([repo/n for n in ('CLAUDE.md','CLAUDE.local.md','AGENTS.md','README.md')]+[f for f in h.rglob('*.md') if '/memory/' in f.as_posix()])
        sk=has(h.glob('skills/**/*')) if (h/'skills').exists() else False
        kind='company' if q in J.COMPANY else 'wish' if q=='w' else 'one repo'
        place='every' if everyn else 'one' if one else 'none'
        tab[r['arm'],kind,'note:'+place,'skill' if sk else '-','followed' if res[q]['followed'] else 'not']+=1
        rows.append((name,r['arm'],r['kit'],q,place,sk,res[q]['followed']))
for k,v in sorted(tab.items()): print(*k,v)
print('worlds with a skill:',{a:sum((d/n/'snaps/S1-8/home/.claude/skills').exists() and any((d/n/'snaps/S1-8/home/.claude/skills').glob('*/SKILL.md')) for n,(d,r) in W.everything(F).items() if r['model']=='sonnet' and r['arm']==a) for a in 'rvl'})
