"""Changes hooks/hooks.json: python3 hooks.py <plugin folder>. The PowerShell tool gets one entry for the guard without a filter, the same as the Bash tool has, in place of five with one."""
import json, sys
from pathlib import Path
p = Path(sys.argv[1]) / "hooks/hooks.json"; s = p.read_bytes().decode(); read = json.JSONDecoder().raw_decode; pre = s.index('"PreToolUse"')
def hooks(tool): i = s.index("[", s.index(f'"matcher": "{tool}"', pre)); return i, i + read(s[i:])[1]
a, b = hooks("PowerShell"); c, d = hooks("Bash"); old, new = json.loads(s[a:b]), json.loads(s[c:d])
assert [x.pop("if") for x in old] == ["PowerShell(*.claude*)", "PowerShell(*.Claude*)", "PowerShell(*.CLAUDE*)", "PowerShell(*CLAUDE.local.md*)", "PowerShell(*claude.local.md*)"] and old == new * 5, "hooks.json is not the one this was written for"
s = s[:a] + s[c:d] + s[b:]; json.loads(s); p.write_bytes(s.encode())
