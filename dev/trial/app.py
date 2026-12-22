"""Trial, on GitHub's machines only: does the real Claude Code call the guard for these paths? The model's server is a stand-in: no model, no account. All values are made up."""
import json, os, shutil, subprocess, sys, tempfile, threading
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
assert os.environ.get("GITHUB_ACTIONS"); PLAN = []; SEEN = []; KEY = "8f14e45fceea167a" "5a36dedd4bea2543"
class Server(BaseHTTPRequestHandler):
    def log_message(self, *a): pass
    def do_GET(self): self.send_response(404); self.send_header("content-length", "0"); self.end_headers()
    do_HEAD = do_GET
    def do_POST(self):
        body = json.loads(self.rfile.read(int(self.headers.get("content-length", 0))) or b"{}"); msgs = body.get("messages", []); tools = [t.get("name") for t in body.get("tools", [])]
        n = sum(c.get("type") == "tool_result" for m in msgs if isinstance(m.get("content"), list) for c in m["content"])
        if "count_tokens" in self.path: return self.reply(json.dumps({"input_tokens": 10}), "application/json")
        if tools: SEEN.append({"tools": tools, "messages": msgs, "all": json.dumps([body.get("system"), msgs], ensure_ascii=False)})
        use = PLAN[n] if tools and n < len(PLAN) else None
        block = {"type": "tool_use", "id": f"toolu_{n:04d}", "name": use[0], "input": {}} if use else {"type": "text", "text": ""}
        delta = {"type": "input_json_delta", "partial_json": json.dumps(use[1])} if use else {"type": "text_delta", "text": "done"}
        msg = {"id": f"msg_{n}", "type": "message", "role": "assistant", "model": body.get("model", "m"), "content": [], "stop_reason": None, "stop_sequence": None, "usage": {"input_tokens": 10, "output_tokens": 1}}
        stop = "tool_use" if use else "end_turn"
        if not body.get("stream"): return self.reply(json.dumps({**msg, "content": [{**block, "input": use[1]} if use else {"type": "text", "text": "done"}], "stop_reason": stop}), "application/json")
        ev = [("message_start", {"message": msg}), ("content_block_start", {"index": 0, "content_block": block}), ("content_block_delta", {"index": 0, "delta": delta}), ("content_block_stop", {"index": 0}),
              ("message_delta", {"delta": {"stop_reason": stop, "stop_sequence": None}, "usage": {"output_tokens": 5}}), ("message_stop", {})]
        self.reply("".join(f"event: {k}\ndata: {json.dumps({**d, 'type': k})}\n\n" for k, d in ev), "text/event-stream")
    def reply(self, s, kind):
        b = s.encode(); self.send_response(200); self.send_header("content-type", kind); self.send_header("content-length", str(len(b))); self.end_headers(); self.wfile.write(b)

def results(): return ["".join(x.get("text", "") for x in c["content"]) if isinstance(c.get("content"), list) else str(c.get("content")) for m in SEEN[-1]["messages"] if isinstance(m.get("content"), list) for c in m["content"] if c.get("type") == "tool_result"]
srv = ThreadingHTTPServer(("127.0.0.1", 8765), Server); threading.Thread(target=srv.serve_forever, daemon=True).start()
print(subprocess.run([shutil.which("claude"), "--version"], capture_output=True, text=True).stdout.strip())
for arm, plugin in (("released", Path("dev/trial/plugin").resolve()), ("repaired", Path("plugin").resolve())):
    t = Path(tempfile.mkdtemp()).resolve(); home = t / "home"; proj = t / "proj"; (home / ".claude/rules").mkdir(parents=True); proj.mkdir()
    env = {k: v for k, v in os.environ.items() if not k.startswith(("CLAUDE", "ANTHROPIC", "GITHUB_", "RUNNER_", "ACTIONS_")) and k.upper() != "HOME"}
    env.update(HOME=str(home), USERPROFILE=str(home), ANTHROPIC_BASE_URL="http://127.0.0.1:8765", ANTHROPIC_API_KEY="not-a-key", CLAUDE_CODE_DISABLE_NONESSENTIAL_TRAFFIC="1", DISABLE_AUTOUPDATER="1")
    P = [".claude/rules", ".Claude/Rules", ".CLAUDE/rules", ".claude/Rules"]; plan = []; names = []
    for i, p in enumerate(P):
        f = home / p / f"n{i}.md"; plan.append(["Write", {"file_path": str(f), "content": f"token: {KEY}"}]); names.append(("Write", p, f))
        g = home / p / f"b{i}.md"; plan.append(["Bash", {"command": f"mkdir -p '{g.parent.as_posix()}' && echo 'token: {KEY}' > '{g.as_posix()}'"}]); names.append(("Bash", p, g))
        e = home / p / f"e{i}.md"; e.parent.mkdir(parents=True, exist_ok=True); e.write_text("a plain note\n"); plan += [["Read", {"file_path": str(e)}], ["Edit", {"file_path": str(e), "old_string": "a plain note", "new_string": f"token: {KEY}"}]]; names += [None, ("Edit", p, e)]
    q = proj / "claude.local.md"; plan.append(["Write", {"file_path": str(q), "content": f"token: {KEY}"}]); names.append(("Write", "claude.local.md", q))
    PLAN[:] = plan; SEEN.clear()
    r = subprocess.run([shutil.which("claude"), "-p", "go on", "--plugin-dir", str(plugin), "--permission-mode", "bypassPermissions", "--output-format", "stream-json", "--verbose"], capture_output=True, env=env, cwd=proj, timeout=400, stdin=subprocess.DEVNULL)
    R = results() if SEEN else []; print(arm, "exit", r.returncode, "answers", len(R), "of", len(plan), r.stderr.decode("utf-8", "replace")[-300:])
    for n, x in zip(names, R):
        if n: print("  ", arm, n[0], n[1], "refused" if "secret guard: blocked" in x else "ran", "| on disk:", n[2].exists() and KEY in n[2].read_text(errors="replace"), "" if "blocked" in x else "| " + x[:90].replace(chr(10), " "))
