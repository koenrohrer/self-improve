"""Builds the notes page template: embeds the fonts and the palette into notes-page.src.html.
Run `npm install` in this folder once, then `python3 build.py`.
The page may have 130,734 bytes (dev/test_page.py) and has 130,574 since row 136: 160 are left for the next change."""
import base64, json, os
HERE=os.path.dirname(os.path.abspath(__file__))
F=os.path.join(HERE,'node_modules','@fontsource','')
def b64(p): return base64.b64encode(open(F+p,'rb').read()).decode()
t=open(os.path.join(HERE,'notes-page.src.html')).read()
for k,n in (('__F_STRAND__','strand'),('__F_TITLE__','strand-title')): t=t.replace(k,base64.b64encode(open(os.path.join(HERE,'fonts',n+'.woff2'),'rb').read()).decode())      # drawn by strand_font.py
t=t.replace('__F_P400__',b64('ibm-plex-mono/files/ibm-plex-mono-latin-400-normal.woff2'))
t=t.replace('__F_P500__',b64('ibm-plex-mono/files/ibm-plex-mono-latin-500-normal.woff2'))
from math import cos, sin, radians
def hexof(L,C,h):
    a=C*cos(radians(h)); bb=C*sin(radians(h))
    l=(L+0.3963377774*a+0.2158037573*bb)**3; m=(L-0.1055613458*a-0.0638541728*bb)**3; s=(L-0.0894841775*a-1.2914855480*bb)**3
    rgb=[4.0767416621*l-3.3077115913*m+0.2309699292*s,-1.2684380046*l+2.6097574011*m-0.3413193965*s,-0.0041960863*l-0.7034186147*m+1.7076147010*s]
    out=[]
    for x in rgb:
        x=min(1,max(0,x)); x=12.92*x if x<=0.0031308 else 1.055*x**(1/2.4)-0.055
        out.append(round(min(1,max(0,x))*255))
    return '#%02x%02x%02x'%tuple(out)
def lum(hx):
    v=[int(hx[i:i+2],16)/255 for i in (1,3,5)]
    v=[x/12.92 if x<=0.03928 else ((x+0.055)/1.055)**2.4 for x in v]
    return 0.2126*v[0]+0.7152*v[1]+0.0722*v[2]
def cr(a,b):
    la,lb=sorted((lum(a),lum(b)),reverse=True); return round((la+0.05)/(lb+0.05),2)
#            L     C     hue. Light is glass-fibre laminate, dark is the bottle green of a circuit board.
LIGHT=dict(paper=(.925,.018,160), raise_=(.965,.012,160), text=(.23,.035,170), ink=(.36,.07,166), mute=(.455,.035,168),
    you=(.585,.215,32), claude=(.25,.045,170), bare=(.60,.11,62), line=(.80,.028,162), mark=(.36,.07,166), marked=(.965,.012,160), onyou=(.99,.01,60),
    core=(.33,.022,170), core1=(.42,.025,170), core2=(.22,.02,170), core3=(.80,.03,165))
DARK =dict(paper=(.205,.038,168),  raise_=(.26,.044,168), text=(.95,.018,150),  ink=(.90,.055,150), mute=(.76,.04,160),
    you=(.69,.20,36), claude=(.93,.05,110), bare=(.70,.11,66), line=(.37,.045,166), mark=(.90,.055,150), marked=(.235,.045,168), onyou=(.18,.04,30),
    core=(.56,.035,168), core1=(.76,.04,164), core2=(.40,.035,168), core3=(.93,.03,160), deep=(.262,.056,168),
    dyou=(.385,.055,163), dclaude=(.45,.05,158), dbare=(.37,.05,140))      # d...: the same wires where they pass a ring that is not theirs
def block(P):
    H={k:hexof(*v) for k,v in P.items()}
    css=' '.join('--%s: %s;'%(k.rstrip('_'),v) for k,v in H.items())
    return css,H
# Every text colour on every ground it is set on.
def report(H):
    G={'paper':'paper','panel':'raise_'}
    rep={'%s on %s'%(n,g):cr(H[c],H[k]) for n,c in (('text','text'),('label','mute'),('ink','ink')) for g,k in G.items()}
    if 'deep' in H: rep.update({'text on the case':cr(H['text'],H['deep']),'label on the case':cr(H['mute'],H['deep'])})
    rep.update({'pressed button, message':cr(H['paper'],H['ink']),'found word':cr(H['marked'],H['mark']),'old snapshot':cr(H['onyou'],H['you'])})
    return rep
for name,P,ph in (('light',LIGHT,'/*__LIGHT__*/'),('dark',DARK,'/*__DARK__*/')):
    css,H=block(P); t=t.replace(ph,css); print(name,H)
    rp=report(H); low=min(rp.values()); print('  contrast',rp); print('  lowest text contrast',low)
    assert low>=4.5, (name, rp)
    wires={k:cr(H[k],H['paper']) for k in ('you','claude','bare','core')}; print('  wires on paper',wires); assert min(wires.values())>=3, wires
assert '__LIGHT__' not in t and '__DARK__' not in t
import re
t=re.sub(r'(?m)^[ \t]*/\*(?!!).*?\*/[ \t]*\n|[ \t]+/\*(?!!)[^\n]*?\*/(?=\n)','',t,flags=re.S)      # nor does it carry the source's comments
t=re.sub(r'\n[ \t]+','\n',t)      # the source is indented, the page every user gets is not
for body,out in ((r'return ((?:(?!\bthis\b)[^{};])*);',r'\2'),(r'((?:(?!\bthis\b|\barguments\b)[^{}])*)',r'{ \2 }')):      # a small function without a this of its own is written the short way
  t=re.sub(r'function (\((?:\w+(?:, \w+)*)?\)) \{ '+body+r' \}',r'\1 => '+out,t)
t=re.sub(r'(?<!\$)\((\w+)\) =>',r'\1 =>',t)
t=re.sub(r'(?s)(<style>)(.*?)(</style>)',lambda m:m[1]+re.sub(r'(?s)@font-face \{.*?\}|[ \t]*([{};,])\s*|(?<=[a-z0-9]): (?=[^{}]*[;})])',lambda k:k[1] or (':' if k[0]==': ' else k[0]),m[2])+m[3],t)      # nor are there blanks or line ends between its styles; the fonts stay as they are, evals/experiments_page.py copies them
assert t.count('__DATA__')==1 and t.isascii()
import sys
# python3 build.py --to DIR writes the template into a copy of the plugin (an experiment's variant) and leaves the repo's alone
TO=sys.argv[sys.argv.index('--to')+1] if '--to' in sys.argv else None
DEST=os.path.join(TO,'skills','notes-page','scripts') if TO is not None else os.path.join(HERE,'..','plugin','skills','notes-page','scripts')
open(os.path.join(DEST,'notes-page.template.html'),'w').write(t)
data=json.dumps(json.load(open(os.path.join(HERE,'sample-data.json')))).replace('</','<\\/')
SAMPLE=TO.rstrip('/')+'-sample.html' if TO is not None else os.path.join(HERE,'sample','notes-page-sample.html')
os.makedirs(os.path.dirname(SAMPLE),exist_ok=True)
open(SAMPLE,'w').write(t.replace('__DATA__',data))
print('template bytes',len(t))
