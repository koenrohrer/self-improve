import subprocess,os,re,sys
s=open('plugin/hooks/secret-guard.sh',encoding='utf-8').read(); bash=r"C:\Program Files\Git\bin\bash.exe" if os.name=='nt' else '/bin/bash'
head=s[:s.index('DONE=0; [ "${1:-}" = --signed ]')]
defs='\n'.join(l.strip().replace('local ','') for l in s.splitlines() if re.match(r'\s*local (GAP|NAMES)=',l))
pw=re.search(r'rest=\$t; (re="\(passw\(or\)\?d\|passphrase\).*?")\n',s)[1]
KW=re.search(r"KW='.*?'",s)[0]
b=head+'\n'+defs+'\n'+KW+'\n'+pw+'; r3=$re\n'+r'''
r1="$NAMES[,)]?$Q*$GAP[[:blank:]]*$SEPS[[:space:]]*$Q*$VAL"; r2="$NAMES$Q*([[:blank:]]+\\([^)]{1,60}\\))?[[:blank:]]+$Q*$VAL"; r4=$KW; r5='(^|[^A-Za-z0-9])(AKIA|ASIA)[0-9A-Z]{16}([^A-Za-z0-9]|$)'; r6="$NAMES[,)]?$Q*[^:=]*$SEPS"
line="- the gateway release queue ledger vault region deploys friday runbook owner"; long=""; for i in {1..78}; do long+=$'\n'$line; done
nm=$long$'\n'"- Rotate the API key each quarter see docs/keys.md"$long; nm=${nm: -6000}
shopt -s nocasematch
for r in r1 r2 r3 r4 r5 r6; do for x in "x" "$line" "- The password for staging lives in the vault under team/gateway" "$long" "$nm"; do a=$EPOCHREALTIME; for i in {1..20}; do [[ $x =~ ${!r} ]]; h=$?; done; z=$EPOCHREALTIME; echo "$r ${#x} signs, hit $h: $(( (${z/./}-${a/./})/20 )) us"; done; done
'''
open('m.sh','w',encoding='utf-8',newline='\n').write(b); p=subprocess.run([bash,'m.sh'],stdin=subprocess.DEVNULL,capture_output=True,text=True); print(p.stdout,p.stderr[:500])
