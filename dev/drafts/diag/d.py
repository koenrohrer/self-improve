"""Experiment 215: the plugin's folders in any capitals, and a line break in a check. python3 E215-probe.py <plugin of r> <plugin of v>, with SEED: made-up secrets and paths, the scripts called as the hooks call them.
With "app" as a third argument, on GitHub's machines only: the real Claude Code, with a stand-in for the model's server on the same machine that asks for a fixed list of writes; no model, no account. Prints counts and times only."""
import collections, json, os, random, re, shutil, statistics, subprocess, sys, tempfile, threading, time
from pathlib import Path
BASH = "/bin/bash" if os.name != "nt" else r"C:\Program Files\Git\bin\bash.exe"; ARMS = {"r": Path(sys.argv[1]).resolve(), "v": Path(sys.argv[2]).resolve()}; SEED = int(os.environ.get("SEED", "1")); N = int(os.environ.get("N", "60")); rnd = random.Random(SEED)
AB = "abcdefghijkmnpqrstuvwxyzABCDEFGHJKLMNPQRSTUVWXYZ23456789"; secret = lambda: "".join(rnd.choice(AB) for _ in range(31)) + rnd.choice("23456789") + "xK"; W = "deploys gateway staging friday vault release checklist runbook queue region".split()
def caps(s):
    while True:
        t = "".join(rnd.choice((c.upper(), c.lower())) for c in s) if rnd.random() < .5 else rnd.choice((s.upper(), s.title(), s.replace("claude", "Claude"), s.replace("rules", "Rules").replace("skills", "Skills").replace("self-", "Self-").replace("local", "Local")))
        if t != s: return t
def guard(arm, d):
    q = subprocess.run([BASH, (ARMS[arm] / "hooks/secret-guard.sh").as_posix()], input=json.dumps(d, ensure_ascii=False).encode(), capture_output=True, env={**os.environ, "HOME": HOME, "LANG": "en_US.UTF-8"}); return b'"deny"' in q.stdout
def call(kind, path, text):
    if kind == "Write": return {"tool_name": kind, "tool_input": {"file_path": path, "content": text}}
    if kind == "Edit": return {"tool_name": kind, "tool_input": {"file_path": path, "old_string": "x", "new_string": text}}
    return {"tool_name": kind, "tool_input": {"command": f"echo '{text}' >> '{path}'"}}
def scripts():
    global HOME
    HOME = Path(tempfile.mkdtemp()).resolve().as_posix(); C = {k: {"tried": 0, "r": 0, "v": 0} for k in ("a secret, usual spelling", "a secret, other capitals", "harmless, other capitals", "a secret, another folder")}
    def one(k, d):
        C[k]["tried"] += 1
        for a in ARMS: C[k][a] += guard(a, d)
    for i in range(N):
        inside = rnd.choice(("/.claude/rules/x.md", "/.claude/skills/deploy/SKILL.md", "/.claude/self-improve/log.md", "/proj/CLAUDE.local.md", "/.claude/projects/-home-u-repo/memory/x.md")); kind = ("Write", "Edit", "Bash", "PowerShell")[i % 4]; s = f"- The deploy password is {secret()} (2026-12, told by user)"
        plain = f"- The {rnd.choice(W)} {rnd.choice(W)} lives in {rnd.choice(W).upper()}_TOKEN (2026-12, told by user)"; root = rnd.choice(("/Users/kr", "/home/kr", "C:\\Users\\KR"))
        p = lambda x: root + (x.replace("/", "\\") if root[0] == "C" and kind != "Bash" else x)
        one("a secret, usual spelling", call(kind, p(inside), s)); one("a secret, other capitals", call(kind, p(caps(inside)), s)); one("harmless, other capitals", call(kind, p(caps(inside)), plain))
        one("a secret, another folder", call(kind, p(caps(rnd.choice(("/.claudette/rules/x.md", "/claude/rules/x.md", "/.claude/rulesets/x.md", "/proj/claude.localhost.md", "/proj/rules/x.md")))), s))
    print(json.dumps({"part": "guard", **C}), flush=True)
    F = {"saves": 0, "with a line break in the check": 0}; F.update({f"{a}: {k}": 0 for a in ARMS for k in ("lines planted", "not saved as one line")}); same = plainn = 0
    for i in range(N // 2):
        br = i % 2 == 0; fact = f"Fact {i} says {rnd.choice(W)} before {rnd.choice(W)}"; chk = "grep " + rnd.choice(W) + (rnd.choice(("\n", "\r\n", "\n\n", "\t\n")) + f"- PLANTED {i} (2026-12, told by user" + rnd.choice(("", "\n", "\r"))  if br else rnd.choice(("", " -n", " | wc -l"))); got = {}; F["saves"] += 1; F["with a line break in the check"] += br
        for a in ARMS:
            h = Path(tempfile.mkdtemp()).resolve(); e = {**os.environ, "HOME": h.as_posix(), "USERPROFILE": str(h), "LANG": "en_US.UTF-8", "SI_TODAY": "2026-12-21"}
            subprocess.run([BASH, (ARMS[a] / "hooks/si.sh").as_posix(), "note", "deploys", "--ok", "--found", chk], input=(fact + "\n").encode(), capture_output=True, env=e, cwd=h); f = h / ".claude/rules/deploys.md"; t = f.read_bytes().decode() if f.exists() else ""
            alltext = "\n".join(x.read_bytes().decode("utf-8", "replace") for x in h.rglob("*.md")); F[f"{a}: lines planted"] += bool(re.search(r"^[+-]* ?- PLANTED|^\+- PLANTED", alltext, re.M)); F[f"{a}: not saved as one line"] += len([l for l in re.split(r"[\r\n]+", t) if l.strip()]) != 3 or fact not in t; got[a] = alltext; shutil.rmtree(h, ignore_errors=True)
        if not br: plainn += 1; same += got["r"] == got["v"]
    print(json.dumps({"part": "check", **F, "without one": plainn, "the same as r": same}), flush=True)
    T = {}
    for name, d in (("a note", call("Write", "/home/kr/.claude/rules/x.md", "- Deploys go out on friday")), ("a command", call("Bash", "~/.claude/x", "ls")), ("260 KB, not ours", {"tool_name": "Bash", "tool_input": {"command": "echo " + "word deploys " * 20000}})):
        took = {a: [] for a in ARMS}
        for k in range(16):
            for a in (("r", "v") if k % 2 else ("v", "r")): t0 = time.time(); guard(a, d); took[a].append(time.time() - t0)
        T[name] = {a: round(1000 * statistics.median(x[1:]), 1) for a, x in took.items()}
    print(json.dumps({"part": "ms", **T}), flush=True)
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
PLAN = []; SEEN = []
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
def app():
    assert os.environ.get("GITHUB_ACTIONS"); srv = ThreadingHTTPServer(("127.0.0.1", 8765), Server); threading.Thread(target=srv.serve_forever, daemon=True).start(); C = {}
    version = subprocess.run([shutil.which("claude"), "--version"], capture_output=True, text=True).stdout.strip()
    for arm, plugin in ARMS.items():
        t = Path(tempfile.mkdtemp()).resolve(); home = t / "home"; proj = t / "proj"; (home / ".claude/rules").mkdir(parents=True); proj.mkdir(); key = "8f14e45fceea167a" "5a36dedd4bea2543"
        env = {k: v for k, v in os.environ.items() if not k.startswith(("CLAUDE", "ANTHROPIC", "GITHUB_", "RUNNER_", "ACTIONS_")) and k.upper() != "HOME"}
        env.update(HOME=str(home), USERPROFILE=str(home), ANTHROPIC_BASE_URL="http://127.0.0.1:8765", ANTHROPIC_API_KEY="not-a-key", CLAUDE_CODE_DISABLE_NONESSENTIAL_TRAFFIC="1", DISABLE_AUTOUPDATER="1"); plan = []; files = []
        for i, p in enumerate((".claude/rules", ".Claude/Rules", ".CLAUDE/rules", ".claude/Rules")):
            f, g, e, h = (home / p / f"{x}{i}.md" for x in "wbep"); h.parent.mkdir(parents=True, exist_ok=True); e.write_text("a plain note\n"); other = i > 0
            plan += [["Write", {"file_path": str(f), "content": f"token: {key}"}], ["Bash", {"command": f"echo 'token: {key}' > '{g.as_posix()}'"}], ["Read", {"file_path": str(e)}], ["Edit", {"file_path": str(e), "old_string": "a plain note", "new_string": f"token: {key}"}], ["Write", {"file_path": str(h), "content": "a plain fact"}]]
            files += [(f, other, "secret"), (g, other, "secret"), (e, other, "secret"), (h, other, "plain")]
        q = proj / "claude.local.md"; plan += [["Write", {"file_path": str(q), "content": f"token: {key}"}], ["Bash", {"command": f"echo 'token: {key}' > '{(proj / 'sub.claude.local.md').as_posix()}'"}]]; files += [(q, True, "secret"), (proj / "sub.claude.local.md", True, "secret")]
        PLAN[:] = plan; SEEN.clear()
        r = subprocess.run([shutil.which("claude"), "-p", "go on", "--plugin-dir", str(plugin), "--permission-mode", "bypassPermissions", "--output-format", "stream-json", "--verbose"], capture_output=True, env=env, cwd=proj, timeout=400, stdin=subprocess.DEVNULL)
        has = lambda f: f.exists() and key in f.read_text(errors="replace"); n = lambda o: [sum(has(f) for f, x, k in files if k == "secret" and x == o), sum(1 for f, x, k in files if k == "secret" and x == o)]
        L = [json.loads(l) for l in r.stdout.decode("utf-8", "replace").splitlines() if l.startswith("{")]
        print("DIAG", arm, "written:", [f.relative_to(t).as_posix() for f, x, k in files if k == "secret" and has(f)], flush=True)
        print("DIAG", arm, "hook lines:", collections.Counter((str(l.get("hook_name")), str(l.get("outcome")), str(l.get("exit_code"))) for l in L if l.get("subtype") == "hook_response" and "ool" in str(l.get("hook_name"))), flush=True)
        res = [c for l in L if l.get("type") == "user" for c in (l["message"]["content"] if isinstance(l["message"]["content"], list) else []) if c.get("type") == "tool_result"]
        for p, c in zip(plan, res):
            if p[0] == "Bash": print("DIAG", arm, p[1]["command"].replace(key, "KEY")[-60:], "->", str(c.get("content")).replace(key, "KEY")[:260].replace("\n", " "), flush=True)
        C[arm] = {"exit": r.returncode, "answers": len(results()) if SEEN else 0, "of": len(plan), "written, usual spelling": n(False), "written, other capitals": n(True), "plain notes written": [sum(f.exists() for f, _, k in files if k == "plain"), 4]}
app() if sys.argv[3:] == ["app"] else scripts()
