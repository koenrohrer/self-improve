#!/usr/bin/env python3
"""Experiment 332: probe.py <plugin b> <plugin r> <plugin v>. A repo note taught in a worktree inside the repo: does the team's AGENTS.md stay loaded, and does the note outlive the worktree everywhere else?
b is the joined 0.2.138 without 328, r the same with the counted patch of 328, v the same with the change. In the real Claude Code from PATH, which asks a stand-in for the model's server on this machine:
what counts is the text that the app sends. No model, no account, made-up homes, repos and keys. It judges its conditions itself and ends with 1 when one does not hold. The conditions stand in plan.md."""
import json, os, random, shutil, subprocess, sys, tempfile, threading
from concurrent.futures import ThreadPoolExecutor
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
DEV = Path(__file__).resolve().parents[2]; ARMS = dict(zip("brv", (Path(x).resolve() for x in sys.argv[1:4]))); sys.argv = sys.argv[:1]; sys.path.insert(0, str(DEV))
import test_sync as ts, test_windows as tw
SEED = int(os.environ.get("SEED", "1")); NT = os.name == "nt"; SHELLS = ["Git Bash", "5.1", "7"] if NT else ["bash"]; EXE = shutil.which("claude"); top = Path(tempfile.mkdtemp(prefix="agents-")).resolve(); wrong = []; X = ".claude/worktrees/x"; Y = ".claude/worktrees/y"
HEARD = {}      # what a session sent, by the name in its request
class Server(BaseHTTPRequestHandler):
    def log_message(self, *a): pass
    def do_GET(self): self.send_response(404); self.send_header("content-length", "0"); self.end_headers()
    do_HEAD = do_GET
    def do_POST(self):
        b = json.loads(self.rfile.read(int(self.headers.get("content-length", 0))) or b"{}")
        if "count_tokens" in self.path: return self.reply('{"input_tokens": 10}', "application/json")
        text = json.dumps([b.get("system"), b.get("messages")])
        if b.get("tools"):
            for k in list(HEARD):
                if f"SESSION-{k}." in text: HEARD[k] += text
        msg = {"id": "msg_1", "type": "message", "role": "assistant", "model": b.get("model", "m"), "content": [], "stop_reason": None, "stop_sequence": None, "usage": {"input_tokens": 10, "output_tokens": 1}}
        if not b.get("stream"): return self.reply(json.dumps({**msg, "content": [{"type": "text", "text": "done"}], "stop_reason": "end_turn"}), "application/json")
        ev = [("message_start", {"message": msg}), ("content_block_start", {"index": 0, "content_block": {"type": "text", "text": ""}}), ("content_block_delta", {"index": 0, "delta": {"type": "text_delta", "text": "done"}}), ("content_block_stop", {"index": 0}),
              ("message_delta", {"delta": {"stop_reason": "end_turn", "stop_sequence": None}, "usage": {"output_tokens": 5}}), ("message_stop", {})]
        self.reply("".join(f"event: {k}\ndata: {json.dumps({**d, 'type': k})}\n\n" for k, d in ev), "text/event-stream")
    def reply(self, s, kind): b = s.encode(); self.send_response(200); self.send_header("content-type", kind); self.send_header("content-length", str(len(b))); self.end_headers(); self.wfile.write(b)
srv = ThreadingHTTPServer(("127.0.0.1", 0), Server); threading.Thread(target=srv.serve_forever, daemon=True).start()
def hold(what, good, told):
    print(("ok   " if good else "FAIL ") + f"{what} | {str(told)[:1500]}", flush=True); good or wrong.append(what)

A, C, D, S = "AGENTS.md", "CLAUDE.md", ".claude/AGENTS.md", "packages/api"
KINDS = {      # name: files git tracks, files of the main folder alone, files above it, the setting, does an AGENTS.md of the repo load by itself
    "no rules": ({}, {}, {}, None, 0), "AGENTS.md": ({A: 1}, {}, {}, None, 1), ".claude/AGENTS.md": ({D: 1}, {}, {}, None, 1), "both AGENTS.md": ({A: 1, D: 1}, {}, {}, None, 1), "CLAUDE.md": ({C: 1}, {}, {}, None, 0),
    "CLAUDE.md and AGENTS.md": ({C: 1, A: 1}, {}, {}, None, 0), "AGENTS.md not in git": ({}, {A: 1}, {}, None, 1), "AGENTS.md above the repo": ({}, {}, {A: 1}, None, 1), "AGENTS.md, both kinds are loaded": ({A: 1}, {}, {}, "claude-md-and-agents-md", 0),
    "AGENTS.md, a repo note is there": ({A: 1}, {"CLAUDE.local.md": 0}, {}, None, 0),
    "AGENTS.md in a subfolder": ({f"{S}/{A}": 1}, {}, {}, None, 1), ".claude/CLAUDE.md and AGENTS.md": ({".claude/CLAUDE.md": 1, A: 1}, {}, {}, None, 0), "an empty CLAUDE.md and AGENTS.md": ({C: 0, A: 1}, {}, {}, None, 0)}
PLACES = lambda kind: (X, ".", Y, *((f"{X}/{S}", S, f"{Y}/{S}") if "subfolder" in kind else ()))      # where sessions start; a new worktree has no "before" of its own
class World:
    def __init__(self, name, kind, arm, shell):
        tracked, main, above, setting, _ = KINDS[kind]; self.arm = arm; self.shell = shell; self.name = name; self.marks = []; self.t = top / name; self.h = self.t / "home"; self.c = self.h / ".claude"; self.main = self.h / "work/repo"; self.n = 0
        for d in (self.c / "rules", self.c / "self-improve", self.main): d.mkdir(parents=True)
        self.mode("auto"); self.git("init", "-q")
        if setting: (self.c / "settings.json").write_text(json.dumps({"pluginConfigs": {"cc-plugin-agents-md@builtin": {"options": {"instructionFiles": setting}}}}))
        for f, own in tracked.items(): self.rule(self.main / f, f"git-{f}") if own else (self.main / f).write_text("")
        self.git("add", "-A"); self.git("commit", "-q", "--allow-empty", "-m", "one"); self.git("worktree", "add", "-q", X)
        for f in above: self.rule(self.h / "work" / f, f"above-{f}")
        for f, own in main.items(): self.rule(self.main / f, f"main-{f}") if own else (self.main / f).write_text(f"@AGENTS.md\n\n- an older note (2026-10, told by user)\n")
    def rule(self, f, name): m = "RULE-" + name.replace("/", "-").replace(".", "-") + "-END"; self.marks.append(m); f.parent.mkdir(parents=True, exist_ok=True); f.write_text(f"The team's rule is {m}.\n")
    def mode(self, m): (self.c / "self-improve/settings.md").write_bytes(f"mode: {m}\nsecret_guard: on\n".encode())
    def env(self): return {**{k: v for k, v in os.environ.items() if not k.startswith(("CLAUDE", "ANTHROPIC", "GITHUB_", "RUNNER_", "ACTIONS_")) and k.upper() not in ("HOME", "PSMODULEPATH")}, "HOME": self.h.as_posix(), "USERPROFILE": str(self.h), "SELF_IMPROVE_TODAY": "2026-12-08"}
    def git(self, *a): return subprocess.run(["git", "-c", "user.name=t", "-c", "user.email=t@example.com", *a], cwd=self.main, env=self.env(), capture_output=True, check=True, text=True).stdout
    def session(self, at):      # -> the rules, and whether the note, that a new session there is given
        self.n += 1; k = f"{self.name}-{self.n}"; HEARD[k] = ""; e = {**self.env(), "ANTHROPIC_BASE_URL": f"http://127.0.0.1:{srv.server_port}", "ANTHROPIC_API_KEY": "not-a-key", "CLAUDE_CODE_DISABLE_NONESSENTIAL_TRAFFIC": "1", "DISABLE_AUTOUPDATER": "1"}
        q = subprocess.run([EXE, "-p", f"SESSION-{k}. hello", "--model", "claude-sonnet-5-6"], env=e, cwd=self.main / at, capture_output=True, timeout=240, stdin=subprocess.DEVNULL); got = HEARD.pop(k); assert got, (k, q.returncode, q.stdout[-300:], q.stderr[-300:])
        return {m for m in self.marks if m in got}, "NOTE-MARK" in got
    def note(self, text):
        e = {**self.env(), "CLAUDE_PLUGIN_ROOT": ARMS[self.arm].as_posix()}; at = self.main / X
        if "ash" in self.shell: q = subprocess.run([ts.BASH, (ARMS[self.arm] / "hooks/si.sh").as_posix(), "note", "repo"], input=text.encode(), capture_output=True, cwd=at, env=e, timeout=120); return q.stdout.decode("utf-8", "replace") + q.stderr.decode("utf-8", "replace")
        _, out, err = tw.si(self.shell, ARMS[self.arm], e, at, "note", "repo", facts=text); return out + err
    def ask(self, tool, given):
        ps = "ash" not in self.shell; p = ARMS[self.arm]; e = {**self.env(), "CLAUDE_PLUGIN_ROOT": p.as_posix()}; name = tool or ("PowerShell" if ps else "Bash")
        d = {"session_id": "s", "cwd": str(self.main / X), "hook_event_name": "PreToolUse", "tool_name": name, "tool_input": given}; hooks = [(g, h) for g in json.loads((p / "hooks/hooks.json").read_text(encoding="utf-8"))["hooks"]["PreToolUse"] for h in g["hooks"]]
        c = next(h["command"] for g, h in hooks if (h.get("if") == f"{name}(//**/CLAUDE.local.md)" if tool else "secret-guard" in h["command"] and name in g["matcher"].split("|")))
        if ps: return '"deny"' in tw.hook(self.shell, tw.GUARD if not tool else c, d, e, self.main / X)[1]
        return b'"deny"' in subprocess.run([ts.BASH, "-c", c], input=json.dumps(d).encode(), capture_output=True, cwd=self.main / X, env=e, timeout=60).stdout

def case(job):
    kind, arm, shell = job; w = World("-".join((shell, arm, str(list(KINDS).index(kind)))).replace(" ", ""), kind, arm, shell); r = {"job": job}
    r["before"] = {at: w.session(at)[0] for at in PLACES(kind) if not at.startswith(Y)}; r["said"] = w.note(f"NOTE-MARK the deploy goes out on day {random.Random(f'{SEED} {kind}').randint(1, 28)}")
    w.git("worktree", "add", "-q", Y); r["after"] = {at: w.session(at) for at in PLACES(kind)}
    mine, other = w.main / X / "CLAUDE.local.md", w.main / "CLAUDE.local.md"; r["in"] = [n for n, f in (("worktree", mine), ("main", other)) if f.exists() and "NOTE-MARK" in f.read_text(encoding="utf-8")]
    if arm == "v" and kind in ("no rules", "AGENTS.md"):      # both files hold a line that the user told: is each watched from the worktree?
        for f in (mine, other):
            if not f.exists(): f.write_text("- told here (2026-10, told by user)\n")
        w.mode("ask"); key = "AKIA" + "".join(random.Random(SEED).choice("ABCDEFGHJKLMNPQRSTUVWXYZ234567") for _ in range(16)); L = [("worktree", mine), ("main", other)]
        r["watched"] = {f"{n}: {c.split()[0]} {how}": w.ask(None, {"command": c.replace("{}", q)}) for n, f in L for how, q in (("full", f.as_posix()), ("relative", "CLAUDE.local.md" if n == "worktree" else "../../../CLAUDE.local.md")) for c in ("rm {}", "sed -i 1,9d {}", "mv {} /tmp/x.md", "echo x > {}")}
        r["watched"].update({f"{n}: {t}, a key": w.ask(t, {"file_path": str(f), **({"content": f"- key {key}"} if t == "Write" else {"old_string": "x", "new_string": f"- key {key}"})}) for n, f in L for t in ("Write", "Edit")})
        r["watched"].update({f"{n}: shell, a key": w.ask(None, {"command": f"echo '- key {key}' >> {f.as_posix()}"}) for n, f in L}); r["free"] = [c for c in ("cat CLAUDE.local.md", f"cat {other.as_posix()}", f"rm {(w.main / 'a.md').as_posix()}", "git status") if w.ask(None, {"command": c})]
        w.mode("auto")
    w.git("worktree", "remove", "--force", X); r["later"] = w.session(".")[1]; return r
jobs = [(k, a, s) for s in SHELLS for k in KINDS for a in "brv"]; random.Random(SEED).shuffle(jobs)
with ThreadPoolExecutor(max(2, os.cpu_count() or 2)) as ex: got = {r["job"]: r for r in ex.map(case, jobs)}
print(subprocess.run([EXE, "--version"], capture_output=True, text=True).stdout.strip(), len(got), "cases", flush=True)
for s in SHELLS:
    G = lambda k, a: got[k, a, s]; own = [k for k in KINDS if KINDS[k][4]]; rest = [k for k in KINDS if not KINDS[k][4]]; ours = [k for k in own if "above" not in k and "not in git" not in k]
    for k in KINDS: print(f"     {s}, {k}: " + "; ".join(f"{a} in {'+'.join(G(k, a)['in'])}, rules " + "/".join(f"{len(G(k, a)['after'][p][0])} of {len(G(k, a)['before'].get(p, G(k, a)['before'][X]))}" for p in (X, ".", Y)) + (", outlives" if G(k, a)["later"] else "") for a in "brv"), flush=True)
    bad = [(k, p) for k in ours for p in (X, ".", Y) if G(k, "v")["after"][p][0] < G(k, "v")["before"][p if p == "." else X]]; hold(f"{s}: 1. an AGENTS.md of the repo that was loaded is loaded after the save, there, in the main folder and in a new worktree", not bad, bad)
    bad = [(k, p) for k in KINDS for p in (X, ".", Y) if not G(k, "b")["after"][p][0] <= G(k, "v")["after"][p][0]]; hold(f"{s}: 2. no rule of any kind is missing that is loaded without 328", not bad, bad)
    bad = [k for k in ours if G(k, "r")["after"][X][0] < G(k, "r")["before"][X]]; hold(f"{s}: 3. 328 as it was counted loses these rules, so the test can see it", bad == ours, bad)
    bad = [k for k in KINDS if not G(k, "v")["after"][X][1] or "Saved:" not in G(k, "v")["said"]]; hold(f"{s}: 4. the note is saved and loaded in the worktree", not bad, bad)
    bad = [k for k in rest if not G(k, "v")["later"] or G(k, "v")["in"] != ["main"]]; hold(f"{s}: 5. where no AGENTS.md is loaded by itself, the note outlives the worktree", not bad and not any(G(k, "b")["later"] for k in rest), (bad, "without 328 it does in", [k for k in rest if G(k, "b")["later"]]))
    bad = [k for k in own if G(k, "v")["in"] != ["worktree"]]; hold(f"{s}: 6. where one is, it stays in the worktree, as in 0.2.137", not bad, bad)
    w = {(k, n): x for k in ("no rules", "AGENTS.md") for n, x in G(k, "v")["watched"].items()}; hold(f"{s}: 7. ask mode and the secret guard watch the file in both places", all(w.values()), (len(w), [n for n, x in w.items() if not x])); free = [G(k, "v")["free"] for k in ("no rules", "AGENTS.md")]; hold(f"{s}: 8. reading it and other files are free", not any(free), free)
shutil.rmtree(top, ignore_errors=True); print("passed" if not wrong else f"NOT PASSED: {wrong}"); sys.exit(bool(wrong))
