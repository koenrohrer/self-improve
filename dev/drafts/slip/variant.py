import sys
p=sys.argv[1]+"/hooks/secret-guard.sh"; t=open(p,encoding="utf-8").read()
def r(a,b):
    global t; assert t.count(a)==1,a; t=t.replace(a,b)
r("c=${p//[0-9]/d}; c=${c//[a-z]/l}; c=${c//[A-Z]/U}","c=${p//[0-9]/0}; c=${c//[a-z]/l}; c=${c//[A-Z]/U}      # 0, no letter: the next step would take it for one")
r("x=${c//ld/}; t=$(( (${#c}","x=${c//l0/}; t=$(( (${#c}"); r("x=${c//dl/}","x=${c//0l/}"); r("x=${c//Ud/}","x=${c//U0/}"); r("x=${c//dU/}","x=${c//0U/}")
open(p,"w",encoding="utf-8").write(t)
t=open(p,encoding="utf-8").read(); a='''    [ "${#p}" -ge 12 ] || continue
'''; assert t.count(a)==1; open(p,"w",encoding="utf-8").write(t.replace(a,a+'''    [[ $p =~ ^[0-9a-f]+$ ]] && continue      # the hash of a commit, an image or a layer in a name
'''))
