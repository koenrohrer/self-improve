"""early.py [N]: "remember that ..." in the real Claude Code, N sessions with a stand-in for the model that answers at once and N where it takes a second, as a model does. Is the user's message in the session's record when the note command runs?"""
import sys, time
from pathlib import Path
__file__ = str(Path(__file__).resolve()); N = int(sys.argv[1]) if len(sys.argv) > 1 else 40
exec(compile(Path(__file__).with_name("walk.py").read_text(encoding="utf-8").split('\na = cc("plugin", "install"')[0], "walk", "exec"))
cc("plugin", "install", "self-improve", "--marketplace", str(src)); session("hello"); me = (src / "plugin/hooks/si.sh").as_posix(); WAIT = [0]; plain = _post
THERE = []
def slow(self):      # is the message in the record at the moment the stand-in answers? Looked at from outside of the session
    time.sleep(WAIT[0]); THERE.append(any("remember that our calls" in f.read_text(encoding="utf-8", errors="replace") for f in (home / ".claude/projects").glob("*/*.jsonl") if f.stat().st_mtime > began)); plain(self)
Server.do_POST = slow; late = 0
for wait in (0, 0.2, 0.5, 1):
    WAIT[0] = wait; n = {}
    for i in range(N):
        began = time.time() - 0.05; THERE.clear()
        got, r, bad, x = session("remember that our calls go through Portkey", [["Bash", {"command": f"bash \"{me}\" note t{str(wait).replace(".", "")}-{i} --ok --session \"$CLAUDE_CODE_SESSION_ID\" <<'EOF'\nOur calls go through Portkey\nEOF"}]])
        k = ("in the record when the stand-in answers: " + ("no call" if not THERE else "yes" if THERE[-2 if len(THERE) > 1 else 0] else "no"), "saved" if r and "Saved:" in r[0] else "NOT SAVED: " + (r[0].splitlines()[-1][:90] if r else "no call")); n[k] = n.get(k, 0) + 1
    print(f"the stand-in answers after {wait} s:", n, flush=True); late += (wait == 1) and sum(v for k, v in n.items() if k[1] != "saved")
sys.exit(bool(late))
