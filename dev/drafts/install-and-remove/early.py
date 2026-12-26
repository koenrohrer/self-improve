"""early.py [N]: "remember that ..." in the real Claude Code, N sessions with a stand-in for the model that answers at once and N where it takes a second, as a model does. Is the user's message in the session's record when the note command runs?"""
import sys, time
from pathlib import Path
__file__ = str(Path(__file__).resolve()); N = int(sys.argv[1]) if len(sys.argv) > 1 else 40
exec(compile(Path(__file__).with_name("walk.py").read_text(encoding="utf-8").split('\na = cc("plugin", "install"')[0], "walk", "exec"))
cc("plugin", "install", "self-improve", "--marketplace", str(src)); session("hello"); me = (src / "plugin/hooks/si.sh").as_posix(); WAIT = [0]; plain = Server.do_POST
def slow(self): time.sleep(WAIT[0]); plain(self)
Server.do_POST = slow; late = 0
for wait in (0, 1):
    WAIT[0] = wait; n = {}
    for i in range(N):
        got, r, bad, x = session("remember that our calls go through Portkey", [["Bash", {"command": f"echo \"in the record: $(cat \"$HOME\"/.claude/projects/*/\"$CLAUDE_CODE_SESSION_ID\".jsonl 2>/dev/null | grep -c 'remember that our calls')\"; bash \"{me}\" note t{wait}{i} --ok --session \"$CLAUDE_CODE_SESSION_ID\" <<'EOF'\nOur calls go through Portkey\nEOF"}]])
        k = (re.sub(r"[1-9]\d*", "yes", (r[0].splitlines() or [""])[0]) if r else "no call", "saved" if r and "Saved:" in r[0] else "NOT SAVED"); n[k] = n.get(k, 0) + 1
    print(f"the stand-in answers after {wait} s:", n, flush=True); late += wait and sum(v for k, v in n.items() if k[1] != "saved")
sys.exit(bool(late))
