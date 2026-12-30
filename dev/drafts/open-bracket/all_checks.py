"""python3 all_checks.py BRANCH > .github/workflows/checks-384.yml   every script check of checks.yml on that branch, with variant.patch applied after each checkout"""
import re,sys
from pathlib import Path
s=(Path(__file__).resolve().parents[3]/'.github/workflows/checks.yml').read_text(encoding='utf-8')
s=re.sub(r'(?m)^name: .*$','name: checks-384',s,count=1)
a=s.index('\non:'); b=s.index('\npermissions:'); s=s[:a]+f'\non: {{push: {{branches: ["{sys.argv[1]}"]}}}}'+s[b:]
s,n=re.subn(r'(?m)^( *)- uses: actions/checkout@\S+[^\n]*\n((?:\1  .*\n)*)',lambda m:m[0]+m[1]+'- run: git apply dev/drafts/open-bracket/variant.patch\n',s)
assert n; print(s,end=''); print(n,'jobs patched',file=sys.stderr)
