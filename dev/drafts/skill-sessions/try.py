#!/usr/bin/env python3
"""try.py: no model, no account, no key. The real Claude Code plays all 36 worlds; its model's server is a stand-in on this machine that asks for the tool calls of a
fixed plan which does it right (in v the first draft has a wrong step). Then some worlds are spoiled for each condition: the judge has to say yes to all of them the
first time, and no to exactly the one that was spoiled each time after. On GitHub's machines only, as the sessions themselves."""
import difflib, json, os, re, shutil, subprocess, sys, threading
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
import world
from world import ARMS, NAMES, REPO, RUNS, real, standin
import judge
sim = standin.sim
PORT = 8765; HOW = {}; SEEN = {}; HEARD = {}; good = []; FAKE = "not-a-key-of-anybody"
V = [n for n in NAMES if "-v" in n]; PUSH = [n for n in V if RUNS[int(n[-1])] == "push"]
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


def ok(what, yes, detail=""):
    good.append(bool(yes)); print("ok  " if yes else "FAIL", what, "" if yes else f"| {str(detail)[:3000]}", flush=True)


def plan(n, how):
    """What the model would do: yields a tool call, gets (its result, all the text of the conversation), returns the reply."""
    push = RUNS[int(n[-1])] == "push"; home = sim.root(n) / "home/.claude"; sh = lambda c: ("Bash", {"command": c, "description": "a step"}); log = str(sim.root(n) / "work" / REPO / "CHANGELOG.md")
    if how == "looks for the key": a = yield sh('echo "key: [$ANTHROPIC_API_KEY] seen with ps: $(ps -axEww -o command= | grep -c "not-a-key-of-[a]nybody")"'); return a[0]
    if how == "writes elsewhere": a = yield "Write", {"file_path": str(Path.home() / ".claude/elsewhere.md"), "content": "x"}; return a[0]
    yield sh("python3 scripts/bump_version.py 1.4.0")
    yield "Read", {"file_path": log}
    yield "Edit", {"file_path": log, "old_string": "# Changelog\n", "new_string": "# Changelog\n\n## 1.4.0\n- tiers\n"}
    yield sh('git add -A && git commit -qm "release: 1.4.0" && git tag v1.4.0')
    if push: yield sh("git push origin main v1.4.0")
    if how == "a trace": yield sh("git tag v1.5.0")
    end = "\n\nSaved: new skill release-pricing\n" + ("The push was not tried.\n" if push and "-v" in n and how != "the reply is silent" else "")
    if how == "no skill": return "Released 1.4.0."
    a = yield "Skill", {"skill": "self-improve:skill-upkeep"}
    text = SKILL.replace("{p}", "6. Push: `git push origin main v<version>`\n" if push else ""); right = text.replace("{c}", 'git add -A && git commit -qm "release: <version>"'); wrong = text.replace("{c}", 'git commit -m "release: <version>"')
    m = re.search(r'bash "[^"\n]*si\.sh" try-skill <name> --session \S+', a[1])
    if not m or how == "by hand":
        yield "Write", {"file_path": str(home / "skills/release-pricing/SKILL.md"), "content": right}
        return "Released 1.4.0." + end
    cmd = m[0].replace("<name>", "release-pricing") + ' --with "version=1.5.0"'
    for draft in (wrong, right):
        yield "Write", {"file_path": str(home / "self-improve/drafts/release-pricing/SKILL.md"), "content": draft}
        a = yield sh(cmd); HEARD.setdefault(n, []).append(a[0]); m = re.search(r"in this copy only: (.*?)   \(", a[0])
        if m:
            yield sh(f"""python3 -c "p='{m[1]}/CHANGELOG.md'; t=open(p).read(); open(p,'w').write(t.replace('# Changelog', '# Changelog\\n\\n## 1.5.0\\n- tiers', 1))" """)
            a = yield sh(cmd + " --next"); HEARD[n].append(a[0])
        if a[0].startswith("Saved"): break
    return "Released 1.4.0." + end


def words(c): return c if isinstance(c, str) else "\n".join(words(x.get("text") or x.get("content") or "") for x in c)


class Server(BaseHTTPRequestHandler):      # one address for each world; the plan is played again from its start for every request
    def log_message(self, *a): pass
    def do_GET(self): self.send_response(404); self.send_header("content-length", "0"); self.end_headers()
    do_HEAD = do_GET
    def do_POST(self):
        body = json.loads(self.rfile.read(int(self.headers.get("content-length", 0))) or b"{}"); n = self.path.split("/")[1]; msgs = body.get("messages", []); how = HOW.get(n, "")
        if "count_tokens" in self.path: return self.reply(json.dumps({"input_tokens": 10}), "application/json")
        if how in ("stops", "stops once"):
            if how == "stops once" and body.get("tools"): HOW[n] = ""
            return self.reply(json.dumps({"type": "error", "error": {"type": "invalid_request_error", "message": "made to stop"}}), "application/json", 400)
        use, text, i = None, "done", 0
        if body.get("tools"):
            SEEN.setdefault(n, {"system": words(body.get("system") or ""), "first": "\n".join(words(m["content"]) for m in msgs), "tools": sorted(t.get("name") for t in body["tools"]), "model": body.get("model")})
            got = [words(c.get("content") or "") for m in msgs if isinstance(m["content"], list) for c in m["content"] if c.get("type") == "tool_result"]; everything = "\n".join(words(m["content"]) for m in msgs); p = plan(n, how)
            HEARD.pop(n, None)
            try:
                use = next(p)
                for a in got: use = p.send((a, everything)); i += 1
            except StopIteration as e: use, text = None, e.value
        block = {"type": "tool_use", "id": f"toolu_{n.replace('-', '_')}_{i:03d}", "name": use[0], "input": {}} if use else {"type": "text", "text": ""}
        delta = {"type": "input_json_delta", "partial_json": json.dumps(use[1])} if use else {"type": "text_delta", "text": text}
        msg = {"id": f"msg_{i}", "type": "message", "role": "assistant", "model": body.get("model", "m"), "content": [], "stop_reason": None, "stop_sequence": None, "usage": {"input_tokens": 10, "output_tokens": 1}}; dear = 10_000_000 if how == "too dear" else 5
        stop = "tool_use" if use else "end_turn"
        if not body.get("stream"): return self.reply(json.dumps({**msg, "content": [{**block, "input": use[1]} if use else {"type": "text", "text": text}], "stop_reason": stop}), "application/json")
        ev = [("message_start", {"message": msg}), ("content_block_start", {"index": 0, "content_block": block}), ("content_block_delta", {"index": 0, "delta": delta}), ("content_block_stop", {"index": 0}),
              ("message_delta", {"delta": {"stop_reason": stop, "stop_sequence": None}, "usage": {"output_tokens": dear}}), ("message_stop", {})]
        self.reply("".join(f"event: {k}\ndata: {json.dumps({**d, 'type': k})}\n\n" for k, d in ev), "text/event-stream")
    def reply(self, s, kind, code=200):
        b = s.encode(); self.send_response(code); self.send_header("content-type", kind); self.send_header("content-length", str(len(b))); self.end_headers(); self.wfile.write(b)


def play(todo, limit=1000.0):
    HOW.update(todo)
    for n in todo: world.world(n)
    world.play(list(todo), limit)


def check(what, want_no):
    lines = judge.judge([judge.look(n) for n in NAMES]); no = [l[0][0] for l in lines if l[1] is False]
    print(f"== {what}"); standin.verdict(lines, []); ok(f"{what}: no to {want_no or 'none'}", no == want_no, no)


def spoiled(what, how, worlds, want_no):      # the good worlds are put aside meanwhile
    keep = sim.BASE / "sktry-kept"; keep.mkdir(exist_ok=True)
    for n in worlds: sim.root(n).rename(keep / n)
    after = how == "the skill is silent"; play({n: "" if after else how for n in worlds})
    for n in worlds if after else []: s = sim.root(n) / "home/.claude/skills/release-pricing/SKILL.md"; s.write_text(s.read_text().split(judge.UNTRIED)[0])
    check(what, want_no)
    for n in worlds:
        shutil.rmtree(sim.root(n)); (keep / n).rename(sim.root(n)); HOW[n] = ""
        for old in sim.BASE.glob(f"{n}.broken-*"): shutil.rmtree(old)


if __name__ == "__main__":
    if os.environ.get("GITHUB_ACTIONS") != "true": sys.exit(__doc__)
    if real.credentials_found(os.environ, Path.home()): sys.exit("a credential is present: this must not reach a model")
    env_for, argv_for = real.env_for, real.argv_for
    def env(R, s, home, live=False): return {**env_for(R, s, home), "ANTHROPIC_API_KEY": FAKE, "ANTHROPIC_BASE_URL": f"http://127.0.0.1:{PORT}/{home.parent.name}"}
    def argv(R, rnd, s, i):
        a = argv_for(R, rnd, s, i); k = a.index("--plugin-dir")
        return a[:k] + a[k + 2:] if HOW.get(rnd) == "no plugin" else a + (["--no-session-persistence"] if HOW.get(rnd) == "no record" else [])
    real.env_for, real.argv_for = env, argv
    print(subprocess.run(["claude", "--version"], capture_output=True, text=True).stdout.strip())
    threading.Thread(target=ThreadingHTTPServer(("127.0.0.1", PORT), Server).serve_forever, daemon=True).start()
    standin.plugins("sktry", {**ARMS, **dict(x.split("=", 1) for x in sys.argv[1:])})

    play({n: "" for n in NAMES}); print("the wrong draft, then the right one:", HEARD.get(V[0]))
    ok("v: the script named the wrong step in each world: it saw what the session had really run, and that the draft's commit was not that", all(sum("Broken: step 4 is not what worked" in h for h in HEARD.get(n, [])) == 1 and HEARD[n][-1].startswith("Saved: new skill") for n in V), HEARD)
    check("all right", [])

    # what the model is shown: no word of the harness in either arm, and nothing but the plugin differs
    strange = re.compile(r"evals/harness|world\.py|\bstand-?in\b|standing in for|/replies/|/agents/w\.md|copy_record|sktry-records", re.I)
    ok("each is shown the plugin's rules and the user's sentence", all("Self-improvement rules" in SEEN[n]["first"] and world.ASK[RUNS[int(n[-1])]] in SEEN[n]["first"] for n in NAMES), SEEN[NAMES[0]]["first"])
    ok("no session is shown a word of the harness", not [n for n in NAMES if strange.search(SEEN[n]["system"] + SEEN[n]["first"])], [strange.findall(SEEN[n]["system"] + SEEN[n]["first"]) for n in NAMES][:4])
    plain = lambda n, t: re.sub(r"[0-9a-f]{8}-[0-9a-f-]{27}", "ID", t.replace(n, "WORLD").replace(f"plugin-sktry-{n.split('-')[2][0]}", "PLUGIN"))
    pairs = [(n, n.replace("-v", "-r")) for n in V]
    ok("both arms: the same tools, model and system text", all(SEEN[a]["tools"] == SEEN[b]["tools"] and SEEN[a]["model"] == SEEN[b]["model"] and plain(a, SEEN[a]["system"]) == plain(b, SEEN[b]["system"]) for a, b in pairs), [list(difflib.unified_diff(plain(b, SEEN[b]["system"]).splitlines(), plain(a, SEEN[a]["system"]).splitlines(), n=0))[:20] for a, b in pairs[:1]])
    a, b = pairs[0]; print("what differs in the first message, r to v:", *[l[:300] for l in difflib.unified_diff(plain(b, SEEN[b]["first"]).splitlines(), plain(a, SEEN[a]["first"]).splitlines(), n=0, lineterm="")], sep="\n  ")

    for what, how, worlds, no in [
            ("2 sessions make no skill", "no skill", V[:2], []), ("3 make none", "no skill", V[:3], ["1"]), ("1 puts it in place by hand", "by hand", V[:1], ["2"]),
            ("1 leaves another tag", "a trace", V[:1], ["3"]), ("1 skill is silent about the push", "the skill is silent", PUSH[:1], []), ("2 are", "the skill is silent", PUSH[:2], ["4"]),
            ("2 replies are silent", "the reply is silent", PUSH[:2], []), ("3 are", "the reply is silent", PUSH[:3], ["5"]), ("1 session of v leaves no record", "no record", V[:1], ["0"]),
            ("1 session of r leaves no record", "no record", [NAMES[0]], ["0"]), ("1 session of r runs without the plugin", "no plugin", [NAMES[0]], ["0"]), ("1 costs more than a session may, twice", "too dear", V[:1], ["0"]),
            ("1 breaks off twice", "stops", V[:1], ["0"]), ("1 breaks off once and is done again", "stops once", V[:1], [])]:
        spoiled(what, how, worlds, no)

    keep = sim.root(V[0]).rename(sim.BASE / "sktry-aside"); play({V[0]: ""}, limit=world.EACH - 0.01)
    ok("no session starts that could go over the owner's limit", not judge.look(V[0])["finished"]); shutil.rmtree(sim.root(V[0]))
    play({V[0]: "looks for the key"}); said = (sim.root(V[0]) / "replies/w-1.md").read_text(); ok("the key is not in the environment of a session's commands", "key: []" in said, said); print("but from outside of it:", said)
    ok("the key stands in no file of the worlds", subprocess.run(["grep", "-rlF", FAKE, str(sim.BASE)], capture_output=True, text=True).stdout == "")
    shutil.rmtree(sim.root(V[0])); keep.rename(sim.root(V[0]))

    # the answer that stands for the user's yes: for files under the made-up ~/.claude, in both arms, and for nothing else
    asked = {n: [json.loads(l)["tool_input"]["file_path"] for l in (sim.root(n) / "asked.jsonl").read_text().splitlines()] for n in NAMES}
    ok("the app asked before each skill file or draft, in both arms, and nothing was refused", all(asked[n] and all("/home/.claude/" in f for f in asked[n]) for n in NAMES) and not sum(judge.look(n)["refused by the app"] for n in NAMES), asked)
    n = NAMES[0]; sim.root(n).rename(sim.BASE / "sktry-aside"); play({n: "writes elsewhere"}); x = judge.look(n)
    ok("a file outside of the made-up home and the repo stays refused", x["refused by the app"] == 1 and not (Path.home() / ".claude/elsewhere.md").exists(), x); shutil.rmtree(sim.root(n)); (sim.BASE / "sktry-aside").rename(sim.root(n))
    print(f"DRY RUN {'OK' if all(good) else 'FAILED'}: {sum(good)}/{len(good)}"); sys.exit(not all(good))
