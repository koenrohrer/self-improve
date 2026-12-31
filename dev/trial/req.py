import sys,json,tempfile
from pathlib import Path
h=Path(sys.argv[1]); SHELL=sys.argv[2] if len(sys.argv)>2 else 'bash'; sys.argv=['p',str(h/'r/plugin'),str(h/'v/plugin'),SHELL,'1']
exec(compile((h/'probe.py').read_text().split('\nfixed = ')[0],'probe','exec'))
RAW=TWO+TELL; P='~/.claude/rules/gateway.md'
REM=f'Remove this note from {P}: "{RAW}"'; CHG=f'Change this note in {P}: "{RAW}" to: '
I='<pasted_content id="7c1f">\n%s\n</pasted_content id="7c1f">'; M='<pasted_content>%s</pasted_content>'
A=row('assistant',[T('Done.')]); P0=[row('user','tidy up the readme'),A]
def go(name,rows,cmd):
    res=[]
    for k in 'rvw':
        with tempfile.TemporaryDirectory(ignore_cleanup_errors=True) as t:
            home=Path(t).resolve()/'h'; home.mkdir(); base(home,'save'); (home/'.claude/projects/-p/s-1.jsonl').write_bytes(('\n'.join(rows)+'\n').encode())
            a=COMMANDS.get(cmd[0],cmd[0]) if isinstance(cmd[0],str) else cmd[0]
            said,err=call(h/k/'plugin',home,*a,*cmd[1],*(() if a==('hand',) else ('--session','s-1')),stdin='Tokens live a day\n' if 'replace' in str(a) else '')
            n=(home/'.claude/rules/gateway.md').read_text(); res.append(('GONE' if TWO not in n else 'kept')+('' if not err else ' ERR '+err[:80])); last=said
    print('%-46s 0.2.146 %-5s 0.2.147 %-5s row167 %-5s'%(name,*res),'|',last[:0 if res[2]=='GONE' else 150])
for n,c in (('command',('remove',())),('--answer the request',('remove',('--answer',REM))),('by hand',('hand',()))):
    print('== remove,',n)
    go('typed or unmarked',P0+[row('user',REM)],c); go('first message, unmarked',[row('user',REM)],c)
    go('marked alone, breaks first',P0+[row('user','\n\n'+I%REM)],c); go('marked alone, mark first',P0+[row('user',I%REM)],c); go('marked alone, no id',P0+[row('user','\n\n'+M%REM)],c); go('marked, first message',[row('user','\n\n'+I%REM)],c)
    go('marked + typed please',P0+[row('user','please do this:\n\n'+I%REM)],c); go('marked + typed "remove this note"',P0+[row('user','remove this note:\n\n'+I%REM)],c)
    go('marked, then agent asks, typed yes',P0+[row('user','\n\n'+I%REM),row('assistant',[T(f'Proposed: remove "{TWO}"')]),row('user','yes')],(c[0],('--answer','yes')) if c[0]!='hand' else c)
for n,c in (('command',('replace',())),('--answer the new words',('replace',('--answer','Tokens live a day')))):
    print('== change,',n)
    go('typed or unmarked',P0+[row('user',CHG+'Tokens live a day')],c)
    go('marked paste, new words typed after',P0+[row('user','\n\n'+I%CHG+'\n\nTokens live a day')],c); go('same, mark right before',P0+[row('user','\n\n'+I%CHG+' Tokens live a day')],c); go('same, mark first',P0+[row('user',I%CHG+' Tokens live a day')],c)
    go('all pasted',P0+[row('user','\n\n'+I%(CHG+'Tokens live a day'))],c)
