"""Experiment 370, in the real Claude Code: session.py released|variant PLUGIN [sent]. A session is open (its messages come in one by one), the plugin is installed by another process, then /reload-plugins, then a fact in passing.
The model's server is a stand-in with fixed tool calls (walk.py beside experiment 367): no model, no account, made-up home. Also on Windows, with Git Bash and without: there the plugin's PowerShell script is called.
sent: the first turn after the reload is one that Claude Code starts itself, and the model saves something in it.
variant: every line has to be right. released: the fault has to show, or the test does not see it."""
import sys, time
from pathlib import Path
ARM, PLUG = sys.argv[1], Path(sys.argv[2]).resolve(); _walk = Path(__file__).resolve().parents[1] / "install-and-remove/walk.py"; __file__ = str(_walk)
exec(compile(_walk.read_text(encoding="utf-8").split('\na = cc("plugin", "install"')[0], "walk", "exec"))
shutil.rmtree(src / "plugin"); shutil.copytree(PLUG, src / "plugin"); S = home / ".claude/self-improve/settings.md"; W = "self-improve is installed."
PS = os.name == "nt" and not shutil.which("bash") and not Path(r"C:\Program Files\Git\bin\bash.exe").exists(); TOOL = "PowerShell" if PS else "Bash"; print("Claude Code", cc("--version")[1].strip(), "| the plugin runs in", TOOL, flush=True)
def note(topic, sid, *a):
    fact = f"Our {topic} calls go through Portkey"
    if PS: return [[TOOL, {"command": f"@'\n{fact}\n'@ | & \"{src / 'plugin/hooks/win/si.ps1'}\" note {topic} --session {sid} {' '.join(a)}"}]]
    return [[TOOL, {"command": f"bash \"{(src / 'plugin/hooks/si.sh').as_posix()}\" note {topic} --session {sid} {' '.join(a)} <<'EOF'\n{fact}\nEOF"}]]
class Open:      # one session that stays open
    def __init__(self):
        self.l = []; self.p = subprocess.Popen([exe, "-p", "--input-format", "stream-json", "--output-format", "stream-json", "--verbose", "--include-hook-events", "--allowedTools", TOOL, "Skill"], stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, env=env, cwd=proj)
        threading.Thread(target=lambda: [self.l.append(x.decode("utf-8", "replace")) for x in self.p.stdout], daemon=True).start()
    def sid(self): return next((json.loads(x)["session_id"] for x in self.l if x.startswith("{") and "session_id" in json.loads(x)), "")
    def say(self, text, plan=()):      # -> the whole last request, the message with this text and what the hooks added to it, the results of the tool calls, the hooks that ran
        OLD[0] = len(results()) if SEEN else 0; PLAN[:] = plan; n, k = len(SEEN), len(self.l); self.p.stdin.write((json.dumps({"type": "user", "message": {"role": "user", "content": text}}) + "\n").encode()); self.p.stdin.flush(); end = time.time() + 90
        while time.time() < end and self.p.poll() is None and not any('"type":"result"' in x for x in self.l[k:]): time.sleep(.1)
        a = SEEN[-1]["all"] if len(SEEN) > n else ""; h = [d for d in map(json.loads, (x for x in self.l[k:] if '"hook_response"' in x))]
        return a, a[a.rfind(text[:30]):] if a else "", (results() if a else []), [(d.get("hook_event"), d.get("exit_code")) for d in h]
    def close(self): self.p.stdin.close(); self.p.wait(30)
fault = []
def want(name, good, detail="", shows=False):      # shows: this line is the fault, so the released plugin has to fail it
    if ARM == "released" and shows: fault.append(not good); print(("the fault shows: " if not good else "NO FAULT SEEN: ") + name, flush=True)
    else: ok(name, good, detail)
o = Open(); SEEN.clear(); a, m, r, h = o.say("hello"); want("the open session answers, without the plugin", a and "self-improve" not in m and not S.exists(), (o.l[-3:], a[-300:]))
x = cc("plugin", "install", "self-improve", "--marketplace", str(src)); want("installed from another window", x[0] == 0, x)
a, m, r, h = o.say("we deploy on Tuesdays"); want("before the reload nothing of the plugin runs", not h and "self-improve" not in m, (h, m[-300:]))
o.say("/reload-plugins"); want("the reload starts no session", not S.exists(), h)
if sys.argv[3:] == ["sent"]:
    a, m, r, h = o.say('<task-notification>\n<summary>Background command "x" completed</summary>\n</task-notification>', note("early", o.sid())); want("a turn that Claude Code starts: the hook ran", any(e == "UserPromptSubmit" and c == 0 for e, c in h), h)
    want("a save in that turn writes nothing", r and "Proposed:" in r[-1] and not (R / "early.md").exists(), r, True)
a, m, r, h = o.say("fyi our gateway calls go through Portkey", note("gateway", o.sid())); want("after it the plugin's hook hears the first request", any(e == "UserPromptSubmit" and c == 0 for e, c in h) and "self-improve: " in m, (h, m[:900]))
want("the first request brings the welcome and ask mode", W in m and S.exists() and S.read_text().startswith("mode: ask"), m[:900], True); want("a save without a yes writes nothing", r and "Proposed:" in r[-1] and not (R / "gateway.md").exists(), r, True)
a, m, r, h = o.say("yes", note("gateway", o.sid(), "--ok")); want("after the yes it is saved", (R / "gateway.md").exists() and (ARM == "released" or r and "Saved:" in r[-1]), r); want("the welcome comes once", W not in m, m[:900]); o.close()
o = Open(); SEEN.clear(); a, m, r, h = o.say("fyi our alerts calls go through Portkey", note("alerts", "s-none")); want("the next session: the rules, the note, no welcome", "# Self-improvement rules" in a and "gateway calls go through" in a and W not in a, a[-900:]); want("a save there without a yes writes nothing", r and not (R / "alerts.md").exists(), r, True); o.close()
print(f"{ARM}: {sum(done)}/{len(done)} passed" + (f", the fault shows in {sum(fault)} of {len(fault)}" if fault else "")); sys.exit(not all(done) or ARM == "released" and not all(fault))
