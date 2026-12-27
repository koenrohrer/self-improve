"""running.py: the plugin is installed while a session of the real Claude Code is open, in a terminal window made by script (Linux and Mac). Does it work there before the first start of a session, before and after /reload-plugins?
A stand-in for the model's server, as in walk.py; made-up home."""
import sys, time
from pathlib import Path
__file__ = str(Path(__file__).resolve())
exec(compile(Path(__file__).with_name("walk.py").read_text(encoding="utf-8").split('\na = cc("plugin", "install"')[0], "walk", "exec"))
import fcntl, pty, select, struct, termios
(home / ".claude").mkdir(exist_ok=True)
(home / ".claude.json").write_text(json.dumps({"hasCompletedOnboarding": True, "theme": "dark", "customApiKeyResponses": {"approved": ["not-a-key"], "rejected": []}, "projects": {str(proj): {"hasTrustDialogAccepted": True, "hasCompletedProjectOnboarding": True}}}))
(home / ".claude/settings.json").write_text(json.dumps({"permissions": {"allow": ["Bash", "Skill"]}}))
SCREEN = [""]
def window(*args):
    pid, fd = pty.fork()
    if pid == 0: os.chdir(proj); os.execve(exe, [exe, *args], {**env, "TERM": "xterm-256color"})
    fcntl.ioctl(fd, termios.TIOCSWINSZ, struct.pack("HHHH", 50, 160, 0, 0)); return pid, fd
def look(fd, secs):
    end = time.time() + secs
    while time.time() < end:
        if select.select([fd], [], [], 0.2)[0]:
            try: SCREEN[0] += os.read(fd, 65536).decode("utf-8", "replace")
            except OSError: return
def say(fd, text, plan=(), secs=8):
    PLAN[:] = plan; OLD[0] = len(results()) if SEEN else 0; k = len(SEEN); SCREEN[0] = ""
    os.write(fd, text.encode()); look(fd, 1); os.write(fd, b"\r"); look(fd, secs)
    return SEEN[k:]
SI_ = home / ".claude/self-improve"
def state(): return {"settings": (SI_ / "settings.md").read_text().splitlines()[0] if (SI_ / "settings.md").exists() else None, "log": (SI_ / "log.md").exists(), "state file": (R / "self-improve-state.md").exists(), "notes": sorted(f.name for f in R.glob("*.md") if "state" not in f.name) if R.exists() else []}
def tell(what, got):
    a = got[-1]["all"] if got else ""; last = json.dumps(got[0]["messages"][-1]) if got else ""
    print(f"{what}: requests {len(got)}, the plugin's rules {'# Self-improvement rules' in a}, its skills {'self-improve:capture-knowledge' in a}, its line on this prompt {'self-improve:' in last and 'asking you to remember' in last or 'self-improve: ' in last}, welcome {'self-improve is installed.' in a} | {state()}", flush=True)
me = (src / "plugin/hooks/si.sh").as_posix()
note = lambda t: [["Bash", {"command": f"bash \"{me}\" note {t} --session \"$CLAUDE_CODE_SESSION_ID\" <<'EOF'\nOur {t} calls go through Portkey\nEOF"}]]
pid, fd = window("--permission-mode", "default")      # auto mode asks a real server first; look(fd, 8)
tell("open session, plugin not installed", say(fd, "hello"))
if not SEEN: print(re.sub(r"\x1b\[[0-9;?]*[a-zA-Z]", " ", SCREEN[0])[-1500:]); sys.exit(1)
a = cc("plugin", "install", "self-improve", "--marketplace", str(src)); print("installed in another terminal:", a[0] == 0, state())
tell("before the reload", say(fd, "we always deploy on Tuesdays"))
say(fd, "/reload-plugins", secs=5); print("reload says:", " ".join(re.sub(r"\x1b[\[\]][0-9;?]*[a-zA-Z]?", " ", SCREEN[0]).split())[-300:], "|", state())
g = say(fd, "fyi all our calls go through Portkey", note("gateway"), 12); tell("after the reload, a fact in passing, and a save without --ok", g); print("   the command answered:", results()[-1:]); shown = " ".join(re.sub(r"\x1b[\[\]][0-9;?]*[a-zA-Z]?", " ", SCREEN[0]).split())
if not results(): print("   on the screen:", shown[-1400:])
os.write(fd, b"\x03"); look(fd, .5); os.write(fd, b"\x03"); look(fd, 2); os.close(fd)
got, r, bad, x = session("hello"); print("the next session: welcome", "self-improve is installed." in got, state())
got, r, bad, x = session("fyi all our alerts go to Oncall", note("alerts")); print("and a save there without --ok:", r)
