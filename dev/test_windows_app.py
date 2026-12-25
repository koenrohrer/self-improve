#!/usr/bin/env python3
"""The plugin in the real Claude Code on Windows without Git Bash, on GitHub's machine only: installed from this repo, two sessions, then the same with
PowerShell 7 taken away. The model's server is a stand-in on this machine that asks for the tool calls of a fixed plan: no model, no account, no key.
"planted" does only the part with programs that lie in the folder of the session, for older versions of the app.
So this shows what the app does with the hooks and the commands, and says nothing about what a model makes of them. All keys are fake."""
import itertools, json, os, re, shutil, subprocess, sys, tempfile, threading
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
REPO = Path(__file__).resolve().parent.parent; PWSH = Path(r"C:\Program Files\PowerShell\7"); PLAN = []; SEEN = []; done = []; COUNT = {}; OLD = [0]; SAY = ["done"]; NEW = itertools.count(1)
KEY = "8f14e45fceea167a" "5a36dedd4bea2543"
def ok(name, good, detail=""):
    done.append(bool(good)); print("ok  " if good else "FAIL", name, "" if good else "| " + str(detail)[:2500], flush=True)
class Server(BaseHTTPRequestHandler):
    def log_message(self, *a): pass
    def do_GET(self): self.send_response(404); self.send_header("content-length", "0"); self.end_headers()
    do_HEAD = do_GET
    def do_POST(self):
        body = json.loads(self.rfile.read(int(self.headers.get("content-length", 0))) or b"{}"); msgs = body.get("messages", []); tools = [t.get("name") for t in body.get("tools", [])]
        n = sum(c.get("type") == "tool_result" for m in msgs if isinstance(m.get("content"), list) for c in m["content"]) - OLD[0]
        if "count_tokens" in self.path: return self.reply(json.dumps({"input_tokens": 10}), "application/json")
        if tools: SEEN.append({"tools": tools, "messages": msgs, "all": json.dumps([body.get("system"), msgs], ensure_ascii=False)})
        use = PLAN[n] if tools and 0 <= n < len(PLAN) else None
        new = next(NEW); block = {"type": "tool_use", "id": f"toolu_{new:04d}", "name": use[0], "input": {}} if use else {"type": "text", "text": ""}
        delta = {"type": "input_json_delta", "partial_json": json.dumps(use[1])} if use else {"type": "text_delta", "text": SAY[0]}
        msg = {"id": f"msg_{new}", "type": "message", "role": "assistant", "model": body.get("model", "m"), "content": [], "stop_reason": None, "stop_sequence": None, "usage": {"input_tokens": 10, "output_tokens": 1}}
        stop = "tool_use" if use else "end_turn"
        if not body.get("stream"): return self.reply(json.dumps({**msg, "content": [{**block, "input": use[1]} if use else {"type": "text", "text": "done"}], "stop_reason": stop}), "application/json")
        ev = [("message_start", {"message": msg}), ("content_block_start", {"index": 0, "content_block": block}), ("content_block_delta", {"index": 0, "delta": delta}), ("content_block_stop", {"index": 0}),
              ("message_delta", {"delta": {"stop_reason": stop, "stop_sequence": None}, "usage": {"output_tokens": 5}}), ("message_stop", {})]
        self.reply("".join(f"event: {k}\ndata: {json.dumps({**d, 'type': k})}\n\n" for k, d in ev), "text/event-stream")
    def reply(self, s, kind):
        b = s.encode(); self.send_response(200); self.send_header("content-type", kind); self.send_header("content-length", str(len(b))); self.end_headers(); self.wfile.write(b)
def results(): return ["".join(x.get("text", "") for x in c["content"]) if isinstance(c.get("content"), list) else str(c.get("content")) for m in SEEN[-1]["messages"] if isinstance(m.get("content"), list) for c in m["content"] if c.get("type") == "tool_result"]
def pass_(label, port, plugin=REPO / "plugin"):
    t = Path(tempfile.mkdtemp(prefix="wa ")).resolve(); home = t / "Zo\u00eb \u00dc"; proj = t / "my pr\u00f6j"; home.mkdir(); proj.mkdir(); R = home / ".claude/rules"
    src = t / "the repo"; src.mkdir(); shutil.copytree(plugin, src / "plugin"); shutil.copytree(REPO / ".claude-plugin", src / ".claude-plugin")
    env = {k: v for k, v in os.environ.items() if not k.startswith(("CLAUDE", "ANTHROPIC", "GITHUB_", "RUNNER_", "ACTIONS_")) and k.upper() not in ("HOME", "PSMODULEPATH")}
    env.update(USERPROFILE=str(home), ANTHROPIC_BASE_URL=f"http://127.0.0.1:{port}", ANTHROPIC_API_KEY="not-a-key", CLAUDE_CODE_DISABLE_NONESSENTIAL_TRAFFIC="1", DISABLE_AUTOUPDATER="1")
    exe = shutil.which("claude")
    def cc(*a, cwd=proj): q = subprocess.run([exe, *a], capture_output=True, env=env, cwd=cwd, timeout=240, stdin=subprocess.DEVNULL); return q.returncode, q.stdout.decode("utf-8", "replace"), q.stderr.decode("utf-8", "replace")
    market = json.loads((REPO / ".claude-plugin/marketplace.json").read_text(encoding="utf-8"))["name"]
    a = cc("plugin", "marketplace", "add", str(src)); b = cc("plugin", "install", f"self-improve@{market}"); ok(label + "claude plugin install", a[0] == b[0] == 0, (a, b))
    def session(plan, text, *more, cwd=proj):
        OLD[0] = len(results()) if more else 0; PLAN[:] = plan; SEEN.clear(); return cc("-p", text, *more, "--output-format", "stream-json", "--verbose", "--include-hook-events", "--permission-mode", "bypassPermissions", cwd=cwd)
    def planted():      # programs in a repo's own .claude folder, under the names of those that the hooks start; each writes down how it was started
        import test_windows as tw
        for at in (".claude/rules", ".claude/skills/x"):
            d = proj / at; tw.plant(d); env.pop("NODEFAULTCURRENTDIRECTORYINEXEPATH", None); rc, out, err = session([["PowerShell", {"command": "'plain' > a.md"}], ["PowerShell", {"command": f"'token: {KEY}' > b.md"}]], "go", cwd=d); r = results() if SEEN else []; got = tw.started(d)
            ok(label + f"a session in {at}: no planted program is started with the plugin's words", len(r) == 2 and not any(x in y for y in got for x in ("secret-guard", "si.ps1", "si.sh")), (got, r, out[-1500:], err))
            COUNT[label + at] = {"started by the app itself": [x[-160:] for x in got], "a key stopped": "secret guard: blocked" in "".join(r), "the hooks": [[h.get("outcome"), h.get("exit_code"), (h.get("stderr") or "")[:120]] for h in map(json.loads, (l for l in out.splitlines() if '"hook_response"' in l)) if h.get("hook_event") == "PreToolUse"]}; shutil.rmtree(proj / ".claude", ignore_errors=True)
    env.update({"CLAUDE_CODE_USE_POWERSHELL_TOOL": "1"} if sys.argv[1:] == ["planted"] else {})
    if sys.argv[1:] == ["planted"]: return planted()
    rc, out, err = session([], "hello"); first = SEEN[-1]["all"] if SEEN else ""
    ok(label + "first session: rules, welcome, and how to run the commands", "# Self-improvement rules" in first and "first session since the plugin was installed" in first and "has no Git Bash" in first, (rc, out[-2000:], err))
    ok(label + "there is a PowerShell tool and no Bash tool", SEEN and "PowerShell" in SEEN[-1]["tools"] and "Bash" not in SEEN[-1]["tools"], SEEN and SEEN[-1]["tools"])
    m = re.search(r'& \\"([^"\\]+/si\.ps1)\\"', first); me = m[1] if m else ""; ok(label + "the line names a script that is there", me and Path(me).exists(), first[-1500:])
    run = lambda c: ["PowerShell", {"command": c}]; note = lambda fact, *a: run(f"@'\n{fact}\n'@ | & \"{me}\" note portkey {' '.join(a)}")
    rules = str(R / "x.md")
    plan = [note("calls go through the gateway in Z\u00fcrich \u2192 na\u00efve", "--ok"), note("second fact", "--ok"), run(f'& "{me}" undo'),
            ["Write", {"file_path": rules, "content": f"token: {KEY}"}], run(f"Set-Content '{rules}' 'token: {KEY}'"), ["Write", {"file_path": rules.lower().replace(".claude\\rules", ".Claude\\Rules"), "content": f"token: {KEY}"}],
            ["Write", {"file_path": str(R / "plain.md"), "content": "a plain note"}], run(f'& "{me}" history'), run(f"'token: {KEY}' > '{R / 'y.md'}'")]
    ways = home / ".claude/self-improve/settings.md"; asks = ways.read_bytes(); ways.write_bytes(asks.replace(b"mode: ask", b"mode: auto"))      # a new install asks first; that comes below
    rc, out, err = session(plan, "undo that"); ways.write_bytes(asks); r = results() if SEEN else []; r += [""] * (len(plan) - len(r))
    ok(label + "saved with its accents", "Saved: calls go through the gateway in Z\u00fcrich \u2192 na\u00efve ->" in r[0], r[0])
    f = R / "portkey.md"; ok(label + "undone", "Saved: second fact" in r[1] and "Undone: no longer saved: second fact" in r[2] and f.exists() and "second" not in f.read_text(encoding="utf-8"), r[1:3])
    ok(label + "the guard stops Write, the PowerShell tool, and Write to the folder in other capitals", all("secret guard: blocked" in x and KEY not in x for x in r[3:6]) and not (R / "x.md").exists(), r[3:6])
    COUNT[label + "writes of a key stopped, of 4"] = sum("secret guard: blocked" in x for x in r[3:6] + r[8:9])
    through = [n for n, x in zip(("Write", "Set-Content", "Write, other capitals", ">"), r[3:6] + r[8:9]) if "secret guard: blocked" not in x]      # which one, and how every start of the guard ended: "cancelled" is one that ran past its time limit
    if through: COUNT[label + "writes of a key not stopped"] = {"which": through, "guard": [[d["hook_name"], d.get("outcome"), d.get("exit_code"), "deny" in d.get("stdout", "")] for d in map(json.loads, (l for l in out.splitlines() if '"hook_response"' in l)) if d.get("hook_event") == "PreToolUse"]}
    ok(label + "the guard stops a key that is written with >", "secret guard: blocked" in r[8] and not (R / "y.md").exists(), r[8])
    if (R / "y.md").exists(): (R / "y.md").unlink()
    ok(label + "a plain note goes through", (R / "plain.md").exists(), r[6]); ok(label + "history shows both", "[undone]" in r[7] and "[undoes 2]" in r[7], r[7])
    heard = [json.loads(l) for l in out.splitlines() if '"hook_response"' in l]; bad = [h for h in heard if h.get("exit_code") != 0 and (h.get("hook_event"), h.get("outcome")) != ("Stop", "cancelled")]      # Stop runs in the background, and "claude -p" ends without waiting for it
    ok(label + "no hook failed", heard and not bad, bad[:3])
    for what, path in (("small letters", str(home) + r"\.claude\x.md"), ("a capital", str(home) + r"\.Claude\x.md")):      # how often the app starts the guard for one command: more than one entry of hooks.json can fit
        rc, out, err = session([run(f"Test-Path '{path}'")], "look"); COUNT[f"{label}guard starts for one command, {what}"] = sum('"hook_response"' in l and '"PreToolUse"' in l for l in out.splitlines())
    rc, out, err = session([run(f"'token: {KEY}' > rules\\z.md"), run("'plain' > rules\\w.md")], "go on", cwd=home / ".claude"); r = results() if SEEN else []
    ok(label + "a key written by a short path in a session that runs in .claude is stopped, a plain line is not", len(r) == 2 and "secret guard: blocked" in r[0] and not (R / "z.md").exists() and (R / "w.md").exists(), r); (R / "w.md").unlink(missing_ok=True); (R / "z.md").unlink(missing_ok=True)
    planted()
    rc, out, err = session([], "hello again"); ok(label + "a new session has the note and no welcome", SEEN and "calls go through the gateway in Z\u00fcrich \u2192 na\u00efve" in SEEN[-1]["all"] and "first session since" not in SEEN[-1]["all"], out[-1500:])
    # ask mode, the setting of a new install: what the user told changes only after their answer. Then the first note for a repo that has an AGENTS.md
    told = str(f); now = lambda: f.read_text(encoding="utf-8") if f.exists() else ""; as_is = now(); change = lambda *a: run(f"@'\nall calls skip it\n'@ | & \"{me}\" note portkey --replace \"calls go\" --ok {' '.join(a)}")
    SAY[0] = "Proposed: calls go through the gateway in Z\u00fcrich becomes all calls skip it. Shall I?"
    plan = [run('"id:$env:CLAUDE_CODE_SESSION_ID code:$env:CLAUDECODE"'), change('--answer "tidy up"'), ["Read", {"file_path": told}], ["Edit", {"file_path": told, "old_string": "calls go", "new_string": "calls fly"}], run(f"Remove-Item '{told}'"), run(f"'x' > '{told}'")]
    rc, out, err = session(plan, "tidy up"); r = results() if SEEN else []; r += [""] * (len(plan) - len(r)); kept = [as_is != "" and "the user told you this line" in x for x in (r[1], r[3], r[4], r[5])]
    COUNT[label + "told lines kept, of 4"] = sum(kept); COUNT[label + "told line still there"] = now() == as_is; COUNT[label + "the PowerShell tool has the session id"] = bool(re.search(r"id:\S+ code:1", r[0]))
    ok(label + "ask mode: the note command, Edit, Remove-Item and > on a told line are refused without an answer", all(kept) and now() == as_is, (r, now()))
    if now() != as_is: f.write_bytes(as_is.encode())
    rc, out, err = session([change('--answer "yes, do that"')], "yes, do that", "--continue"); r = results()[OLD[0]:] if SEEN else []
    ok(label + "ask mode: after the answer in the same session it is changed", r and r[0].startswith("Saved: all calls skip it") and "calls go" not in now(), (r, now(), out[-1500:], err)); SAY[0] = "done"
    # a new note: --ok alone is no yes. "remember that ..." is one, and so is a yes to what was proposed
    rc, out, err = session([note("builds are kept for thirty days", "--ok"), note("the build server is called otter", "--ok")], "remember that builds are kept for thirty days"); r = (results() if SEEN else []) + ["", ""]
    rc, out, err = session([note("the build server is called otter", "--ok")], "yes", "--continue"); r += results()[OLD[0]:] if SEEN else []; r += [""]
    COUNT[label + "a new note with --ok: asked for, not asked for, after a yes"] = [x.split(":")[0].strip() for x in (r[0], r[1], r[4])]
    ok(label + "ask mode: a new note is saved when they ask for it or say yes, and only proposed when the session says so itself", r[0].startswith("Saved: builds") and r[1].startswith("Proposed: the build server") and r[4].startswith("Saved: the build server") and "otter" in now(), (r, now(), out[-1500:], err))
    (proj / "AGENTS.md").write_text("Rule of this repo: MARK-77\n"); session([], "hello"); before = SEEN and "MARK-77" in SEEN[-1]["all"]
    rc, out, err = session([run(f"@'\nhere we squash\n'@ | & \"{me}\" note repo --ok")], "remember that here we squash"); session([], "hello"); after = SEEN and "MARK-77" in SEEN[-1]["all"] and "here we squash" in SEEN[-1]["all"]; COUNT[label + "AGENTS.md loaded before and after the first note"] = [bool(before), bool(after)]
    ok(label + "the first note for a repo leaves its AGENTS.md loaded", before and after, ((proj / "CLAUDE.local.md").read_bytes() if (proj / "CLAUDE.local.md").exists() else None, out[-1500:]))
def both_shells(arms):
    srv = ThreadingHTTPServer(("127.0.0.1", 8765), Server); threading.Thread(target=srv.serve_forever, daemon=True).start()
    for arm, plugin in arms.items(): pass_(arm + "PowerShell 7: ", 8765, plugin)
    PWSH.rename(str(PWSH) + ".away"); ok("PowerShell 7 is gone", not shutil.which("pwsh"), shutil.which("pwsh"))
    for arm, plugin in arms.items(): pass_(arm + "PowerShell 5.1: ", 8765, plugin)
if __name__ == "__main__":
    if os.name != "nt" or not os.environ.get("GITHUB_ACTIONS"): sys.exit(__doc__)
    ok("no bash can be found", not (shutil.which("bash") or shutil.which("sh"))); print(subprocess.run([shutil.which("claude"), "--version"], capture_output=True, text=True).stdout.strip())
    both_shells({"": REPO / "plugin"}); print(COUNT)
    print(f"{sum(done)}/{len(done)} passed"); sys.exit(not all(done))
