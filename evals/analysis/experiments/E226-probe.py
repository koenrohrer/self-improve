"""Experiment 226: the first note for a repo and its AGENTS.md. python3 E226-probe.py <plugin of r> <plugin of v>, with SEED: made-up repos, the note command called as a session calls it.
With "app" as a third argument, on GitHub's machines only: the real Claude Code, with a stand-in for the model's server on the same machine; no model, no account. Is the text of AGENTS.md in what Claude Code sends? Prints counts and times only."""
import json, os, random, re, shutil, statistics, subprocess, sys, tempfile, threading, time
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
BASH = "/bin/bash" if os.name != "nt" else r"C:\Program Files\Git\bin\bash.exe"; ARMS = {"r": Path(sys.argv[1]).resolve(), "v": Path(sys.argv[2]).resolve()}; SEED = int(os.environ.get("SEED", "1")); TURNS = int(os.environ.get("TURNS", "15"))
W = "deploys gateway staging friday vault release checklist runbook queue region".split(); SET = '{"pluginConfigs": {"cc-plugin-agents-md@builtin": {"options": {"instructionFiles": "%s"}}}}'
# name, files of the repo (.. is the folder above), files of ~/.claude, what v has to do: import | say | nothing
OFF = [("AGENTS.md", {"AGENTS.md": 1}, {}, "import"), (".claude/AGENTS.md", {".claude/AGENTS.md": 1}, {}, "import"), ("both", {"AGENTS.md": 1, ".claude/AGENTS.md": 1}, {}, "import"), ("with ~/.claude/CLAUDE.md", {"AGENTS.md": 1}, {"CLAUDE.md": 1}, "import"), ("in the folder above", {"../AGENTS.md": 1}, {}, "say")]
SAME = [("no AGENTS.md", {"README.md": 1}, {}), ("CLAUDE.md beside it", {"AGENTS.md": 1, "CLAUDE.md": 1}, {}), (".claude/CLAUDE.md beside it", {"AGENTS.md": 1, ".claude/CLAUDE.md": 1}, {}), ("CLAUDE.md above it", {"AGENTS.md": 1, "../CLAUDE.md": 1}, {}), ("the user wants no AGENTS.md", {"AGENTS.md": 1}, {"settings.json": SET % "claude-md"})]
def make(t, files, home, words):
    h = t / "home"; p = t / "work/proj"; (h / ".claude").mkdir(parents=True); p.mkdir(parents=True); subprocess.run(["git", "init", "-q", str(p)], check=True, capture_output=True)
    for base, d in ((p, files), (h / ".claude", home)):
        for f, x in d.items(): q = base / f; q.parent.mkdir(parents=True, exist_ok=True); q.write_text(x if isinstance(x, str) else f"- {words(f)}\n", encoding="utf-8", newline="\n") if sys.version_info >= (3, 10) else q.write_text(x if isinstance(x, str) else f"- {words(f)}\n", encoding="utf-8")
    return h, p
def note(arm, h, p, fact, *o):
    env = {k: v for k, v in os.environ.items() if not k.startswith("CLAUDE")}; env.update(HOME=str(h), USERPROFILE=str(h), CLAUDE_PLUGIN_ROOT=ARMS[arm].as_posix(), SELF_IMPROVE_TODAY="2026-12-08")
    return subprocess.run([BASH, (ARMS[arm] / "hooks/si.sh").as_posix(), "note", "repo", "--ok", *o], input=(fact + "\n").encode() if fact else b"", capture_output=True, cwd=p, env=env).stdout.decode("utf-8", "replace")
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
def results(): return []
def scripts():
    rnd = random.Random(SEED); fact = lambda: " ".join(rnd.choice(W) for _ in range(5)) + f" {rnd.randrange(10**6)}"; C = {a: {"repos where a save switches it off": 0, "kept, or the reply says so": 0, "other repos": 0, "nothing added there": 0, "same as r there": 0, "second note adds only itself": 0, "still loaded after undo": 0} for a in ARMS}; T = {a: [] for a in ARMS}
    for turn in range(4):
        for name, files, home, *want in OFF + SAME:
            f1, f2 = fact(), fact(); left = {}
            for arm in ARMS:
                with tempfile.TemporaryDirectory() as d:
                    h, p = make(Path(d).resolve(), files, home, lambda f: "x"); o = note(arm, h, p, f1); q = p / "CLAUDE.local.md"; x = q.read_text(encoding="utf-8"); note(arm, h, p, f2); y = q.read_text(encoding="utf-8"); c = C[arm]; tail = f"- {f1} (2026-12, told by user)\n"; left[arm] = (o, x)
                    need = [f"@{f}" for f in files if f.endswith("AGENTS.md") and ".." not in f]
                    if want:
                        c["repos where a save switches it off"] += 1; c["kept, or the reply says so"] += (x == "\n".join(need) + "\n\n" + tail and "loads it as before" in o) if want[0] == "import" else ("AGENTS.md here" in o and x == tail)
                        note(arm, h, p, "", "--remove", f2); note(arm, h, p, "", "--remove", f1); c["still loaded after undo"] += want[0] == "say" or all(n in q.read_text(encoding="utf-8").split("\n") for n in need)
                    else: c["other repos"] += 1; c["nothing added there"] += x == tail and "AGENTS.md" not in o
                    c["second note adds only itself"] += y == x + tail.replace(f1, f2)
            if not want: C["v"]["same as r there"] += left["r"] == left["v"]
    print(json.dumps({"part": "scripts", **C}), flush=True)
    for i in range(TURNS):
        for arm in (list(ARMS) if i % 2 else list(ARMS)[::-1]):
            with tempfile.TemporaryDirectory() as d:
                h, p = make(Path(d).resolve(), {"AGENTS.md": 1}, {}, lambda f: "x"); t0 = time.perf_counter(); note(arm, h, p, "deploys go out on friday"); T[arm].append(1000 * (time.perf_counter() - t0))
    print(json.dumps({"part": "ms", "a first save": {a: round(statistics.median(x), 1) for a, x in T.items()}}), flush=True)
def app():
    assert os.environ.get("GITHUB_ACTIONS"); srv = ThreadingHTTPServer(("127.0.0.1", 8765), Server); threading.Thread(target=srv.serve_forever, daemon=True).start(); C = {}
    version = subprocess.run([shutil.which("claude"), "--version"], capture_output=True, text=True).stdout.strip()
    for name, files, home, *want in OFF + SAME[1:]:
        for arm in ("no note", "r", "v"):
            with tempfile.TemporaryDirectory(ignore_cleanup_errors=True) as d:
                mark = lambda f: "MARK" + re.sub("[^A-Z]", "", f.upper()) + "X"; h, p = make(Path(d).resolve(), files, home, mark)
                if arm != "no note": note(arm, h, p, "deploys go out on friday SAVEDFACT")
                env = {k: v for k, v in os.environ.items() if not k.startswith(("CLAUDE", "ANTHROPIC", "GITHUB_", "RUNNER_", "ACTIONS_")) and k.upper() != "HOME"}
                env.update(HOME=str(h), USERPROFILE=str(h), ANTHROPIC_BASE_URL="http://127.0.0.1:8765", ANTHROPIC_API_KEY="not-a-key", CLAUDE_CODE_DISABLE_NONESSENTIAL_TRAFFIC="1", DISABLE_AUTOUPDATER="1"); PLAN[:] = []; SEEN.clear()
                r = subprocess.run([shutil.which("claude"), "-p", "go on", "--output-format", "json"], capture_output=True, env=env, cwd=p, timeout=120, stdin=subprocess.DEVNULL)
                all_ = SEEN[-1]["all"] if SEEN else ""; ag = [f for f in files if f.endswith("AGENTS.md")]
                C.setdefault(name, {})[arm] = {"exit": r.returncode, "asked": len(SEEN), "AGENTS.md there": [sum(mark(f) in all_ for f in ag), len(ag)], "times": max([all_.count(mark(f)) for f in ag] or [0]), "the note there": "SAVEDFACT" in all_}
    print(json.dumps({"part": "app", "version": version, "cases": C}), flush=True)
app() if sys.argv[3:] == ["app"] else scripts()
