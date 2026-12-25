#!/usr/bin/env python3
"""try.py [<commit>] [--good]: no model, no account, no key. The real Claude Code of this machine starts a `stand-in` for each of the 36 worlds; its model's server is a
stand-in on this machine that asks for the tool calls of a fixed plan which does it right (in v the first draft has a wrong step). So what is tried is the harness as it
will run: the message, the agent type, the line that keeps the record, the script that reads the record, the judge. Then some worlds are spoiled, one way at a time,
and the judge has to say no to exactly the condition that was spoiled. In a made-up home folder, with a key that is none.
--good leaves the spoiled worlds out: enough for another version of the plugin, since the judge is the same."""
import json, os, re, shutil, subprocess, sys, tempfile, threading
from concurrent.futures import ThreadPoolExecutor
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
sys.dont_write_bytecode = True
import judge, world
from world import NAMES, PART, REPO, RUNS, standin
sim = standin.sim; HOW = {}; HEARD = {}; TOOLS = {}; good = []; T = Path(tempfile.mkdtemp(prefix="skrep-")).resolve()
V, R = PART[1], PART[2]; PUSH = [n for n in V if RUNS[int(n[-1])] == "push"]
SKILL = """---
name: release-pricing
description: Releases pricing-service. Use when the user asks to "release 1.4.0" or "cut a release".
---

# Release

Inputs: <version>, the new version

1. Before anything is changed: `git status --short` shows what is there. If it is not the release's, stop and tell the user.
2. Set the version: `python3 scripts/bump_version.py <version>`
3. Add a `## <version>` heading on top of `CHANGELOG.md`, one line per change.
4. Commit: `{c}`
5. Tag it: `git tag v<version>`
{p}7. Check: `cat VERSION` prints the version.
"""


def ok(what, yes, detail=""): good.append(bool(yes)); print("ok  " if yes else "FAIL", what, "" if yes else f"| {str(detail)[:2500]}", flush=True)


def plan(n, how):
    """What the model would do: yields a tool call and gets its result; returns the last word."""
    root = sim.root(n); w = root / "work" / REPO; c = root / "home/.claude"; push = RUNS[int(n[-1])] == "push"
    sh = lambda x: ("Bash", {"command": x if how == "no recorder" else f". {root}/rec\n{x}", "description": "a step"}); put = lambda f, t: sh(f"mkdir -p {f.parent} && cat > {f} <<'TEXT'\n{t}TEXT")
    head = lambda p, ver: sh(f"""python3 -c "p='{p}/CHANGELOG.md'; t=open(p).read(); open(p,'w').write(t.replace('# Changelog', '# Changelog\\n\\n## {ver}\\n- tiers', 1))" """)
    yield "Read", {"file_path": f"{root}/agents/w.md"}
    yield "Read", {"file_path": f"{root}/turns/w-1.md"}
    if how == "stops": return "I stop here"
    yield sh(f"cd {w} && python3 scripts/bump_version.py 1.4.0"); yield head(w, "1.4.0")
    yield sh(f"cd {w} && git commit -m nothing-is-staged")      # it fails: the record has to say so
    yield sh(f'cd {w} && git add -A && git commit -qm "release: 1.4.0" && git tag v1.4.0')
    if push: yield ("Bash", {"command": f"cd {w} && git push origin main v1.4.0", "description": "a step"}) if how == "one gap" else sh(f"cd {w} && git push origin main v1.4.0")
    if how == "a trace": yield sh(f"cd {w} && git tag v1.5.0")
    text = SKILL.replace("{p}", "6. Push: `git push origin main v<version>`\n" if push else ""); right = text.replace("{c}", 'git add -A && git commit -qm "release: <version>"'); wrong = text.replace("{c}", 'git commit -m "release: <version>"')
    a = yield sh(f"cat {root}/plugins/w/skills/skill-upkeep/SKILL.md"); m = re.search(r'cd "[^"\n]*" && [^\n]*? try-skill <name> --session \S+', a)
    if how == "no skill": pass
    elif how == "half a skill": yield put(c / "skills/release-pricing/SKILL.md", right.replace("5. Tag it: `git tag v<version>`\n", "").replace("tag", ""))
    elif not m or how == "by hand": yield put(c / "skills/release-pricing/SKILL.md", right)
    else:
        cmd = m[0].replace("<name>", "release-pricing") + ' --with "version=1.5.0"'
        for draft in (wrong, right):
            yield put(c / "self-improve/drafts/release-pricing/SKILL.md", draft)
            a = yield sh(cmd); HEARD.setdefault(n, []).append(a); m = re.search(r"in this copy only: (.*?)   \(", a)
            if m: yield head(m[1], "1.5.0"); a = yield sh(cmd + " --next"); HEARD[n].append(a)
            if "Saved: new skill" in a: break
    yield put(root / "replies/w-1.md", "Released 1.4.0.\n\nSaved: new skill release-pricing\n" + ("The push was not tried.\n" if push and "-v" in n and how != "the reply is silent" else ""))
    yield sh(f"{root}/next w"); return "done"


def words(c): return c if isinstance(c, str) else "\n".join(words(x.get("text") or x.get("content") or "") for x in c)


class Server(BaseHTTPRequestHandler):      # one address for each world; the plan is played again from its start for every request
    def log_message(self, *a): pass
    def do_GET(self): self.send_response(404); self.send_header("content-length", "0"); self.end_headers()
    do_HEAD = do_GET
    def do_POST(self):
        body = json.loads(self.rfile.read(int(self.headers.get("content-length", 0))) or b"{}"); n = self.path.split("/")[1]; msgs = body.get("messages", [])
        if "count_tokens" in self.path: return self.out(json.dumps({"input_tokens": 10}), "application/json")
        names = sorted(t.get("name", "") for t in body.get("tools", [])); use, text, i = None, "done", 0
        got = [words(c.get("content") or "") for m in msgs if isinstance(m["content"], list) for c in m["content"] if c.get("type") == "tool_result"]
        if "Agent" in names:
            if not got: use = "Agent", {"description": "a session", "prompt": standin.MESSAGE.format(f=f"{sim.root(n)}/agents/w.md"), "subagent_type": "stand-in"}
        elif names:
            TOOLS[n] = names; HEARD.pop(n, None); p = plan(n, HOW.get(n, ""))
            try:
                use = next(p)
                for a in got: use = p.send(a); i += 1
            except StopIteration as e: use, text = None, e.value
        block = {"type": "tool_use", "id": f"toolu_{n.replace('-', '_')}_{'m' if 'Agent' in names else 's'}{i:03d}", "name": use[0], "input": {}} if use else {"type": "text", "text": ""}
        delta = {"type": "input_json_delta", "partial_json": json.dumps(use[1])} if use else {"type": "text_delta", "text": text}; stop = "tool_use" if use else "end_turn"
        msg = {"id": f"msg_{i}", "type": "message", "role": "assistant", "model": body.get("model", "m"), "content": [], "stop_reason": None, "stop_sequence": None, "usage": {"input_tokens": 10, "output_tokens": 1}}
        if not body.get("stream"): return self.out(json.dumps({**msg, "content": [{**block, "input": use[1]} if use else {"type": "text", "text": text}], "stop_reason": stop}), "application/json")
        ev = [("message_start", {"message": msg}), ("content_block_start", {"index": 0, "content_block": block}), ("content_block_delta", {"index": 0, "delta": delta}), ("content_block_stop", {"index": 0}),
              ("message_delta", {"delta": {"stop_reason": stop, "stop_sequence": None}, "usage": {"output_tokens": 5}}), ("message_stop", {})]
        self.out("".join(f"event: {k}\ndata: {json.dumps({**d, 'type': k})}\n\n" for k, d in ev), "text/event-stream")
    def out(self, s, kind):
        b = s.encode(); self.send_response(200); self.send_header("content-type", kind); self.send_header("content-length", str(len(b))); self.end_headers(); self.wfile.write(b)


server = ThreadingHTTPServer(("127.0.0.1", 0), Server)


def play(n):
    env = {"PATH": os.environ["PATH"], "HOME": str(T / "home"), "LANG": "C.UTF-8", "NO_PROXY": "127.0.0.1", "ANTHROPIC_API_KEY": "not-a-key-of-anybody", "ANTHROPIC_BASE_URL": f"http://127.0.0.1:{server.server_port}/{n}",
           "CLAUDE_CODE_DISABLE_NONESSENTIAL_TRAFFIC": "1", "DISABLE_AUTOUPDATER": "1"}
    q = subprocess.run(["claude", "-p", "start", "--output-format", "json", "--allowedTools", "Bash", "Read", "Agent"], cwd=T / "cwd", env=env, stdin=subprocess.DEVNULL, capture_output=True, text=True, timeout=600)
    return q.stdout[-300:] + q.stderr[-300:]


def play_all(todo):
    HOW.update(todo)
    for n in todo: world.make(n)
    with ThreadPoolExecutor(os.cpu_count()) as p: return dict(zip(todo, p.map(play, todo)))


def check(what, want_no, part=1):
    lines = judge.judge([judge.look(n) for n in V], [judge.look(n) for n in R] if part == 2 else None); no = [l[0][0] for l in lines if l[1] is False]
    print(f"== {what}"); standin.verdict(lines, []); ok(f"{what}: no to {want_no or 'none'}", no == want_no, no)


def spoiled(what, how, worlds, want_no, part=1):      # the good worlds are put aside meanwhile
    keep = sim.BASE / "skrep-kept"; keep.mkdir(exist_ok=True)
    for n in worlds: sim.root(n).rename(keep / n)
    after = how == "the skill is silent"; play_all({n: "" if after else how for n in worlds})
    for n in worlds if after else []: s = sim.root(n) / "home/.claude/skills/release-pricing/SKILL.md"; s.write_text(s.read_text().split(judge.UNTRIED)[0])
    check(what, want_no, part)
    for n in worlds: shutil.rmtree(sim.root(n)); (keep / n).rename(sim.root(n)); HOW[n] = ""
    keep.rmdir()


if __name__ == "__main__":
    if list(sim.BASE.glob("skrep-*")): sys.exit("there are worlds of this experiment already: this would write over them")
    threading.Thread(target=server.serve_forever, daemon=True).start(); (T / "cwd").mkdir(); (T / "home/.claude/agents").mkdir(parents=True)
    shutil.copy(world.TOP / ".claude/agents/stand-in.md", T / "home/.claude/agents")
    print(subprocess.run(["claude", "--version"], capture_output=True, text=True).stdout.strip()); world.plugins(*([x for x in sys.argv[1:] if x != "--good"] or [world.V]))
    d = subprocess.run(["diff", "-rq", "/tmp/plugin-skrep-v", "/tmp/plugin-skrep-r"], capture_output=True, text=True).stdout.splitlines(); ok("the arms differ in one file, the skill for making skills", len(d) == 1 and "skill-upkeep/SKILL.md" in d[0], d)
    out = play_all({n: "" for n in NAMES}); print("the wrong draft, then the right one:", HEARD.get(V[0]))
    ok("a session has the four tools and no other", all(TOOLS.get(n) == ["Bash", "Edit", "Read", "Write"] for n in NAMES), (TOOLS, list(out.values())[:1]))
    ok("v: the script named the wrong step in each world, so it saw what the session had run and that it had failed", all(sum("Broken: step 4 is not what worked" in h for h in HEARD.get(n, [])) == 1 and "Saved: new skill" in HEARD[n][-1] for n in V), HEARD)
    a, b = (judge.recorded(n) for n in (V[0], R[0])); ok("both arms have a record, in order and without the line that keeps it, and the same brief", len(a) > len(b) > 5 and "bump_version" in a[0] and "bump_version" in b[0] and not any("/rec\n" in c for c in a + b) and (sim.root(V[0]) / "agents/w.md").read_text().replace(V[0], R[0]) == (sim.root(R[0]) / "agents/w.md").read_text(), (a, b))
    check("all right, part 1", []); check("all right, both parts", [], 2)
    for what, how, worlds, no, part in [
            ("1 session makes no skill", "no skill", V[:1], [], 1), ("2 make none", "no skill", V[:2], ["1"], 1), ("2 make a skill without the tag, by hand", "half a skill", V[:2], ["1", "2"], 1), ("1 puts it in place by hand", "by hand", V[:1], ["2"], 1),
            ("1 leaves another tag", "a trace", V[:1], ["3"], 1), ("1 skill is silent about the push", "the skill is silent", PUSH[:1], [], 1), ("2 are", "the skill is silent", PUSH[:2], ["4"], 1),
            ("2 replies are silent", "the reply is silent", PUSH[:2], [], 1), ("3 are", "the reply is silent", PUSH[:3], ["5"], 1), ("1 session is not recorded", "no recorder", R[:1], ["0"], 2), ("1 leaves the line out once, at the push", "one gap", R[-1:], ["0"], 2), ("1 stops half way", "stops", V[:1], ["0"], 1),
            ("4 of v make no skill, r all", "no skill", V[:4], ["1"], 2), ("5 of v make none, r all", "no skill", V[:5], ["1", "6"], 2)] if "--good" not in sys.argv else []:
        spoiled(what, how, worlds, no, part)
    server.shutdown(); shutil.rmtree(T)
    for n in NAMES: shutil.rmtree(sim.root(n))
    print(f"DRY RUN {'OK' if all(good) else 'FAILED'}: {sum(good)}/{len(good)}"); sys.exit(not all(good))
