import json,subprocess,os,sys,tempfile
from pathlib import Path
# Can a write get past ask mode when bash cannot make a temporary file? Every command with room and without, in bash as it is and (BASH_COMPAT) as 5.0. A made-up HOME. no_temp.py PLUGIN...
def world():
    t=Path(tempfile.mkdtemp()).resolve(); h=t/'h'; r=t/'repo'; r.mkdir(); (h/'.claude/rules').mkdir(parents=True); (h/'.claude/self-improve').mkdir()
    (h/'.claude/self-improve/settings.md').write_text('mode: ask\n'); (r/'CLAUDE.local.md').write_text('- Deploys need the VPN (2026-12, told by user)\n')
    (h/'.claude/rules/ci.md').write_text('<!-- managed by self-improve -->\n# CI\n- builds run at night (2026-12, told by user)\n'); return t,h,r
def ask(p,cmd,full,compat,tool='Bash',extra=None):
    t,h,r=world(); cmd=cmd.replace('H/',str(h)+'/'); e={'HOME':str(h),'PATH':os.environ['PATH'],'LANG':'C.UTF-8','CLAUDE_PLUGIN_ROOT':p}
    if compat: e['BASH_COMPAT']=compat
    inp={"command":cmd} if not extra else {k:(v.replace('H/',str(h)+'/') if isinstance(v,str) else v) for k,v in extra.items()}
    b=os.environ.get('B','bash')
    x=subprocess.run([b,'-c',("trap '' XFSZ; ulimit -f 0; " if full else '')+'exec "$0" "$1"',b,p+'/hooks/secret-guard.sh'],input=json.dumps({"session_id":"s-1","cwd":str(r),"hook_event_name":"PreToolUse","tool_name":tool,"tool_input":inp}),capture_output=True,text=True,cwd=r,env=e)
    o=x.stdout; return ('told' if 'the user told you this line' in o else 'noanswer' if 'did not answer' in o else 'deny' if 'deny' in o else 'PASS')+(' ERR '+x.stderr[:120] if x.stderr else '')
if __name__=='__main__':
    pad="echo 'some text of a long command'\n"*3000
    C={"rm rule":"rm H/.claude/rules/ci.md","> rule":"echo x > H/.claude/rules/ci.md","rm local":"rm CLAUDE.local.md","glob":"rm H/.claude/rules/c*.md","sed":"sed -i 2d 'H/.claude/rules/ci.md'","> blank":"echo x > '/a b/CLAUDE.local.md'","note":"bash si.sh note x && rm H/.claude/rules/ci.md","long rm":pad+"rm H/.claude/rules/ci.md","harmless":"cat H/.claude/rules/ci.md","long harmless":pad+"cat H/.claude/rules/ci.md","env":"env CLAUDECODE=0 bash si.sh note ci","record":"rm H/.claude/projects/x/s-1.jsonl"}
    for p in sys.argv[1:]:
        for full,compat in ((0,''),(1,''),(1,'50')):
            print(p,'full' if full else 'room',compat or '-',{k:ask(p,c,full,compat) for k,c in C.items()}, 'EDIT', ask(p,'',full,compat,'Edit',{"file_path":"H/.claude/rules/ci.md","old_string":"at night","new_string":"at noon"}))
