"""A stand-in for the model's server, for tests on GitHub's machines: answers every request of Claude Code with a canned reply. No model, no account.
usage: fake_api.py PORT PLANFILE LOG   (the plan: a JSON list of [tool name, input]; each is asked for once, in order, then the reply is "done")"""
import json, sys
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
PLAN = json.load(open(sys.argv[2], encoding="utf-8")); LOG = open(sys.argv[3], "a", encoding="utf-8", buffering=1)
class H(BaseHTTPRequestHandler):
    def log_message(self, *a): pass
    def do_GET(self): self.send_response(404); self.send_header("content-length", "0"); self.end_headers()
    do_HEAD = do_GET
    def do_POST(self):
        body = json.loads(self.rfile.read(int(self.headers.get("content-length", 0))) or b"{}")
        msgs = body.get("messages", []); tools = [t.get("name") for t in body.get("tools", [])]
        done = sum(1 for m in msgs if isinstance(m.get("content"), list) for c in m["content"] if c.get("type") == "tool_result")
        LOG.write(json.dumps({"path": self.path, "tools": tools, "done": done, "system": body.get("system"), "messages": msgs}, ensure_ascii=False) + "\n")
        if "count_tokens" in self.path: return self.reply(json.dumps({"input_tokens": 10}), "application/json")
        use = PLAN[done] if tools and done < len(PLAN) and PLAN[done][0] in tools else None
        block = {"type": "tool_use", "id": f"toolu_{done:04d}", "name": use[0], "input": {}} if use else {"type": "text", "text": ""}
        delta = {"type": "input_json_delta", "partial_json": json.dumps(use[1])} if use else {"type": "text_delta", "text": "done"}
        msg = {"id": f"msg_{done}", "type": "message", "role": "assistant", "model": body.get("model", "m"), "content": [], "stop_reason": None, "stop_sequence": None, "usage": {"input_tokens": 10, "output_tokens": 1}}
        stop = "tool_use" if use else "end_turn"
        if not body.get("stream"):
            msg["content"] = [dict(block, input=use[1]) if use else {"type": "text", "text": "done"}]; msg["stop_reason"] = stop
            return self.reply(json.dumps(msg), "application/json")
        ev = [("message_start", {"message": msg}), ("content_block_start", {"index": 0, "content_block": block}), ("content_block_delta", {"index": 0, "delta": delta}), ("content_block_stop", {"index": 0}),
              ("message_delta", {"delta": {"stop_reason": stop, "stop_sequence": None}, "usage": {"output_tokens": 5}}), ("message_stop", {})]
        self.reply("".join(f"event: {n}\ndata: {json.dumps(dict(d, type=n))}\n\n" for n, d in ev), "text/event-stream")
    def reply(self, s, kind):
        b = s.encode(); self.send_response(200); self.send_header("content-type", kind); self.send_header("content-length", str(len(b))); self.end_headers(); self.wfile.write(b)
ThreadingHTTPServer(("127.0.0.1", int(sys.argv[1])), H).serve_forever()
