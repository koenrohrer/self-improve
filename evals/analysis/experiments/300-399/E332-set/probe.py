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
N = {"CLAUDE.local.md": "@AGENTS.md\n\n- an older note (2026-10, told by user)\n"}; NONE = "<!-- nothing\nyet -->\n"
KINDS = {      # name: files git tracks (1: with a rule, else this text), files of the main folder alone, files above it, the setting
    "no rules": ({}, {}, {}, None), "AGENTS.md": ({A: 1}, {}, {}, None), ".claude/AGENTS.md": ({D: 1}, {}, {}, None), "both AGENTS.md": ({A: 1, D: 1}, {}, {}, None), "CLAUDE.md": ({C: 1}, {}, {}, None), "CLAUDE.md and AGENTS.md": ({C: 1, A: 1}, {}, {}, None),
    ".claude/CLAUDE.md and AGENTS.md": ({".claude/CLAUDE.md": 1, A: 1}, {}, {}, None), "AGENTS.md not in git": ({}, {A: 1}, {}, None), "AGENTS.md above the repo": ({}, {}, {A: 1}, None), "AGENTS.md, both kinds are loaded": ({A: 1}, {}, {}, "claude-md-and-agents-md"),
    "AGENTS.md in a subfolder": ({f"{S}/{A}": 1}, {}, {}, None), "an empty CLAUDE.md and AGENTS.md": ({C: "", A: 1}, {}, {}, None), "CLAUDE.md with a comment and AGENTS.md": ({C: NONE, A: 1}, {}, {}, None), "AGENTS.md, a notes file without text": ({A: 1}, {"CLAUDE.local.md": NONE}, {}, None),
    "no rules, notes": ({}, N, {}, None), "CLAUDE.md, notes": ({C: 1}, N, {}, None), "AGENTS.md, notes": ({A: 1}, N, {}, None), "AGENTS.md above the repo, notes": ({}, N, {A: 1}, None), "AGENTS.md in a subfolder, notes": ({f"{S}/{A}": 1}, N, {}, None), "an empty CLAUDE.md and AGENTS.md, notes": ({C: "", A: 1}, N, {}, None)}
NOTES = [k for k in KINDS if k.endswith(", notes")]; EMPTY = ["an empty CLAUDE.md and AGENTS.md", "CLAUDE.md with a comment and AGENTS.md"]; OWN = ["AGENTS.md", ".claude/AGENTS.md", "both AGENTS.md"]; WATCH = ("no rules", "AGENTS.md, notes")
PLACES = lambda kind: (X, ".", Y, *((f"{X}/{S}", S, f"{Y}/{S}") if "subfolder" in kind else ()))      # where sessions start; a new worktree has no "before" of its own
class World:
    def __init__(self, name, kind, arm, shell):
        tracked, main, above, setting = KINDS[kind]; self.arm = arm; self.shell = shell; self.name = name; self.marks = []; self.t = top / name; self.h = self.t / "home"; self.c = self.h / ".claude"; self.main = self.h / "work/repo"; self.n = 0
        for d in (self.c / "rules", self.c / "self-improve", self.main): d.mkdir(parents=True)
        self.mode("auto"); self.git("init", "-q")
        if setting: (self.c / "settings.json").write_text(json.dumps({"pluginConfigs": {"cc-plugin-agents-md@builtin": {"options": {"instructionFiles": setting}}}}))
        for f, x in tracked.items(): self.rule(self.main / f, f"git-{f}") if x == 1 else (self.main / f).write_text(x)
        self.git("add", "-A"); self.git("commit", "-q", "--allow-empty", "-m", "one"); self.git("worktree", "add", "-q", X)
        for f in above: self.rule(self.h / "work" / f, f"above-{f}")
        for f, x in main.items(): self.rule(self.main / f, f"main-{f}") if x == 1 else (self.main / f).write_text(x)
    def rule(self, f, name): m = "RULE-" + name.replace("/", "-").replace(".", "-") + "-END"; self.marks.append(m); f.parent.mkdir(parents=True, exist_ok=True); f.write_text(f"The team's rule is {m}.\n")
    def mode(self, m): (self.c / "self-improve/settings.md").write_bytes(f"mode: {m}\nsecret_guard: on\n".encode())
    def env(self): return {**{k: v for k, v in os.environ.items() if not k.startswith(("CLAUDE", "ANTHROPIC", "GITHUB_", "RUNNER_", "ACTIONS_")) and k.upper() not in ("HOME", "PSMODULEPATH")}, "HOME": self.h.as_posix(), "USERPROFILE": str(self.h), "SELF_IMPROVE_TODAY": "2026-12-08"}
    def git(self, *a): return subprocess.run(["git", "-c", "user.name=t", "-c", "user.email=t@example.com", *a], cwd=self.main, env=self.env(), capture_output=True, check=True, text=True).stdout
    def session(self, at):      # -> the rules, and whether the note, that a new session there is given
        self.n += 1; k = f"{self.name}-{self.n}"; HEARD[k] = ""; e = {**self.env(), "ANTHROPIC_BASE_URL": f"http://127.0.0.1:{srv.server_port}", "ANTHROPIC_API_KEY": "not-a-key", "CLAUDE_CODE_DISABLE_NONESSENTIAL_TRAFFIC": "1", "DISABLE_AUTOUPDATER": "1"}
        q = subprocess.run([EXE, "-p", f"SESSION-{k}. hello", "--model", "claude-sonnet-5-6"], env=e, cwd=self.main / at, capture_output=True, timeout=240, stdin=subprocess.DEVNULL); got = HEARD.pop(k); assert got, (k, q.returncode, q.stdout[-300:], q.stderr[-300:])
        return {m for m in self.marks if m in got}, "NOTE-MARK" in got
    def note(self, text, at=X):
        e = {**self.env(), "CLAUDE_PLUGIN_ROOT": ARMS[self.arm].as_posix()}; at = self.main / at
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
    mine, other = w.main / X / "CLAUDE.local.md", w.main / "CLAUDE.local.md"; r["file"] = other.read_text(encoding="utf-8") if other.exists() else None; r["in"] = [n for n, f in (("worktree", mine), ("main", other)) if f.exists() and "NOTE-MARK" in f.read_text(encoding="utf-8")]
    if arm == "v" and kind in WATCH:      # both files hold a line that the user told: is each watched from the worktree?
        for f in (mine, other):
            if not f.exists(): f.write_text("- told here (2026-10, told by user)\n")
        w.mode("ask"); key = "AKIA" + "".join(random.Random(SEED).choice("ABCDEFGHJKLMNPQRSTUVWXYZ234567") for _ in range(16)); L = [("worktree", mine), ("main", other)]
        r["watched"] = {f"{n}: {c.split()[0]} {how}": w.ask(None, {"command": c.replace("{}", q)}) for n, f in L for how, q in (("full", f.as_posix()), ("relative", "CLAUDE.local.md" if n == "worktree" else "../../../CLAUDE.local.md")) for c in ("rm {}", "sed -i 1,9d {}", "mv {} /tmp/x.md", "echo x > {}")}
        r["watched"].update({f"{n}: {t}, a key": w.ask(t, {"file_path": str(f), **({"content": f"- key {key}"} if t == "Write" else {"old_string": "x", "new_string": f"- key {key}"})}) for n, f in L for t in ("Write", "Edit")})
        r["watched"].update({f"{n}: shell, a key": w.ask(None, {"command": f"echo '- key {key}' >> {f.as_posix()}"}) for n, f in L}); r["free"] = [c for c in ("cat CLAUDE.local.md", f"cat {other.as_posix()}", f"rm {(w.main / 'a.md').as_posix()}", "git status") if w.ask(None, {"command": c})]
        w.mode("auto")
    w.git("worktree", "remove", "--force", X); r["later"] = w.session(".")[1]; return r
def at_home(job):      # the first repo note, taught in the main folder itself
    kind, arm, shell = job; w = World("-".join((shell, arm, "home", str(list(KINDS).index(kind)))).replace(" ", ""), kind, arm, shell); before = w.session(".")[0]; w.note("NOTE-MARK the deploy goes out on Monday", "."); after = w.session("."); return {"job": job, "before": before, "after": after}
jobs = [(k, a, s) for s in SHELLS for k in KINDS for a in "brv"]; random.Random(SEED).shuffle(jobs); homes = [(k, a, s) for s in SHELLS for k in (*EMPTY, "AGENTS.md", "CLAUDE.md and AGENTS.md") for a in "bv"]
with ThreadPoolExecutor(max(2, os.cpu_count() or 2)) as ex: got = {r["job"]: r for r in ex.map(case, jobs)}; home = {r["job"]: r for r in ex.map(at_home, homes)}
print(subprocess.run([EXE, "--version"], capture_output=True, text=True).stdout.strip(), len(got) + len(home), "cases", flush=True)
for s in SHELLS:
    G = lambda k, a: got[k, a, s]; H = lambda k, a: home[k, a, s]; rest = [k for k in KINDS if k not in NOTES]; was = lambda k, a, p: G(k, a)["before"][p.replace(Y, X)]; now = lambda k, a, p: G(k, a)["after"][p][0]
    for k in KINDS: print(f"     {s}, {k}: " + "; ".join(f"{a} in {'+'.join(G(k, a)['in'])}, rules " + "/".join(f"{len(now(k, a, p))} of {len(was(k, a, p))}" for p in PLACES(k)) + (", outlives" if G(k, a)["later"] else "") for a in "brv"), flush=True)
    bad = [(k, p) for k in KINDS for p in PLACES(k) if not p.startswith(X) and not was(k, "v", p) <= now(k, "v", p)] + [(k, X) for k in OWN + EMPTY if not was(k, "v", X) <= now(k, "v", X)]; hold(f"{s}: 1. what a session was given before the save it is given after it: in the main folder, a new worktree and a subfolder of them, and an AGENTS.md of the repo in the worktree itself too", not bad, bad)
    bad = [(k, p) for k in KINDS for p in PLACES(k) if not now(k, "b", p) <= now(k, "v", p)]; hold(f"{s}: 2. no rule of any kind is missing that is loaded without 328", not bad, bad)
    lost = [k for k in KINDS if any(not now(k, "b", p) <= now(k, "r", p) for p in PLACES(k))]; dim = [k for k in EMPTY if not was(k, "b", X) <= now(k, "b", X) and not H(k, "b")["before"] <= H(k, "b")["after"][0]]; hold(f"{s}: 3. the test can see both faults: 328 as it was counted loses rules, and so does an empty CLAUDE.md without the repair", {*OWN, "AGENTS.md in a subfolder", *EMPTY} <= {*lost} and dim == EMPTY, (lost, dim))
    bad = [k for k in KINDS if not G(k, "v")["after"][X][1] or "Saved:" not in G(k, "v")["said"]]; hold(f"{s}: 4. the note is saved and loaded in the worktree", not bad, bad)
    bad = [k for k in NOTES if not G(k, "v")["later"] or G(k, "v")["in"] != ["main"] or "goes when the worktree" in G(k, "v")["said"]]; hold(f"{s}: 5. where the main folder has notes, the note outlives the worktree", not bad and not any(G(k, "b")["later"] for k in NOTES), (bad, "without 328 it does in", [k for k in NOTES if G(k, "b")["later"]]))
    bad = [k for k in rest if G(k, "v")["in"] != ["worktree"] or G(k, "v")["said"].count("goes when the worktree is removed") != 1 or G(k, "v")["file"] != KINDS[k][1].get("CLAUDE.local.md")]; hold(f"{s}: 6. elsewhere it stays in the worktree, the reply says that it goes with it, and no file in the main folder is made or changed", not bad, bad)
    w = {(k, n): x for k in WATCH for n, x in G(k, "v")["watched"].items()}; hold(f"{s}: 7. ask mode and the secret guard watch the file in both places", len(w) == 44 and all(w.values()), (len(w), [n for n, x in w.items() if not x])); free = [G(k, "v")["free"] for k in WATCH]; hold(f"{s}: 8. reading it and other files are free", not any(free), free)
    bad = [k for k, a, x in homes if x == s and a == "v" and not (H(k, "v")["before"] <= H(k, "v")["after"][0] and H(k, "v")["after"][1])] + ["CLAUDE.md counts as before" for k in ["CLAUDE.md and AGENTS.md"] if H(k, "v")["after"] != H(k, "b")["after"]]; hold(f"{s}: 9. a first note in the main folder itself leaves the rules loaded, beside an empty CLAUDE.md too", not bad, bad)
shutil.rmtree(top, ignore_errors=True); print("passed" if not wrong else f"NOT PASSED: {wrong}"); sys.exit(bool(wrong))
