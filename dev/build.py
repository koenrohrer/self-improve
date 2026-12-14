"""Builds the notes page template: embeds the fonts and the palette into notes-page.src.html.
Run `npm install` in this folder once, then `python3 build.py`."""
import base64, json, os
HERE=os.path.dirname(os.path.abspath(__file__))
F=os.path.join(HERE,'node_modules','@fontsource','')
def b64(p): return base64.b64encode(open(F+p,'rb').read()).decode()
t=open(os.path.join(HERE,'notes-page.src.html')).read()
t=t.replace('__F_DEP__',b64('departure-mono/files/departure-mono-latin-400-normal.woff2'))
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
#            L     C     hue
LIGHT=dict(paper=(.962,.013,85), raise_=(.985,.008,85), text=(.27,.12,268), ink=(.47,.21,266), mute=(.50,.075,266), amber=(.79,.16,78))
DARK =dict(paper=(.17,.05,268),  raise_=(.21,.055,268), text=(.93,.02,85),  ink=(.74,.13,264), mute=(.72,.055,266), amber=(.80,.16,78))
def block(P):
    H={k:hexof(*v) for k,v in P.items()}
    css=' '.join('--%s: %s;'%(k.rstrip('_'),v) for k,v in H.items())
    return css,H
# Every text colour on every ground it is set on. Amber is never text: it is a block or the cursor.
def report(H, paper2, well):
    G={'paper':H['paper'],'paper at the far corner':paper2,'panel':H['raise_'],'opened row':well}
    rep={'%s on %s'%(n,g):cr(H[c],G[g]) for n,c in (('text','text'),('label','mute'),('blue','ink')) for g in G}
    rep['paper on blue (hovered row, pressed button, message)']=cr(H['paper'],H['ink'])
    return rep
EXTRA=dict(
 light="--paper2: %s; --well: %s; --hi: #ffffff; --lo: rgba(15,28,96,.30); --cast: #2348ce; --ext: #0f1c60; --glow: rgba(242,171,25,.16); --lamp: rgba(242,171,25,.55); --bevel-hi: rgba(255,255,255,.38); --bevel-lo: rgba(0,0,0,.4); --grain-a: .06; --c1: %s; --c2: %s; --c3: %s; --a1: %s; --a2: %s; --a3: %s;" % (hexof(.93,.016,262), hexof(.945,.012,262), hexof(.52,.20,265), hexof(.39,.17,266), hexof(.26,.12,268), hexof(.89,.12,88), hexof(.79,.16,78), hexof(.62,.15,58)),
 dark="--paper2: %s; --well: %s; --hi: rgba(160,190,255,.26); --lo: rgba(0,0,0,.62); --cast: #000000; --ext: #2348ce; --glow: rgba(129,169,253,.16); --lamp: rgba(245,175,32,.7); --bevel-hi: rgba(255,255,255,.55); --bevel-lo: rgba(0,0,0,.35); --grain-a: .09; --c1: %s; --c2: %s; --c3: %s; --a1: %s; --a2: %s; --a3: %s;" % (hexof(.12,.045,272), hexof(.135,.045,268), hexof(.95,.015,85), hexof(.80,.035,255), hexof(.60,.08,263), hexof(.91,.12,88), hexof(.80,.16,78), hexof(.60,.15,56)))
GROUND=dict(light=(hexof(.93,.016,262), hexof(.945,.012,262)), dark=(hexof(.12,.045,272), hexof(.135,.045,268)))
for name,P,ph in (('light',LIGHT,'/*__LIGHT__*/'),('dark',DARK,'/*__DARK__*/')):
    css,H=block(P); css+=' '+EXTRA[name]; t=t.replace(ph,css); print(name,H)
    assert '--paper2: %s; --well: %s;'%GROUND[name] in EXTRA[name]
    rp=report(H,*GROUND[name]); low=min(rp.values()); print('  contrast',rp); print('  lowest text contrast',low)
    assert low>=4.5, (name, rp)
assert '__LIGHT__' not in t and '__DARK__' not in t
assert t.count('__DATA__')==1 and t.isascii()
import sys
# python3 build.py --to DIR writes the template into a copy of the plugin (an experiment's variant) and leaves the repo's alone
DEST=os.path.join(sys.argv[sys.argv.index('--to')+1],'skills','notes-page','scripts') if '--to' in sys.argv else os.path.join(HERE,'..','plugin','skills','notes-page','scripts')
open(os.path.join(DEST,'notes-page.template.html'),'w').write(t)
data=json.dumps(json.load(open(os.path.join(HERE,'sample-data.json')))).replace('</','<\\/')
SAMPLE=sys.argv[sys.argv.index('--to')+1].rstrip('/')+'-sample.html' if '--to' in sys.argv else os.path.join(HERE,'sample','notes-page-sample.html')
os.makedirs(os.path.dirname(SAMPLE),exist_ok=True)
open(SAMPLE,'w').write(t.replace('__DATA__',data))
print('template bytes',len(t))
