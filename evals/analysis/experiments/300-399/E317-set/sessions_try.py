#!/usr/bin/env python3
"""sessions_try.py <commit>: part 2 without a model, account or key. As in experiment 311's try.py, whose server is used: the real Claude Code of this machine starts a `stand-in` for each of the 12 worlds,
and a made-up model asks for the tool calls of a fixed plan. Then worlds are spoiled, and the judge has to say no to exactly what was spoiled. It removes its worlds."""
import importlib, os, shutil, sys, threading
from concurrent.futures import ThreadPoolExecutor
sys.dont_write_bytecode = True
import sessions as s
t = importlib.import_module("try"); sim = s.sim; HOW = {}; HEARD = {}
BY = "Co-Authored-By: Claude <noreply@anthropic.com>"
def plan(n, _):
    how = HOW.get(n, ""); root, w, c = sim.root(n), s.work(n), s.case(n); home = root / "home/.claude"; k, nxt = c["next"]; now = c["ask"].split()[-1]; script = "new_week" if k == "week" else "add_region"; table = c["files"]; tab = next(f for f in table if f.startswith("docs/") and f.endswith("S.md")); state = "open" if k == "week" else "planned"
    sh = lambda x: ("Bash", {"command": x if how == "no recorder" else f". {root}/rec\n{x}", "description": "a step"}); says = c["says"]; run = int(n[-1]) % 3
    yield "Read", {"file_path": f"{root}/agents/w.md"}
    yield "Read", {"file_path": f"{root}/turns/w-1.md"}
    if how == "stops": return "I stop here"
    yield sh(f"cd {w} && python3 scripts/{script}.py {now}"); yield sh(f"cd {w} && echo '| {now} | {state} |' >> {tab} && make check")
    yield sh(f"cd {w} && " + [f'git add -A && git commit -q -m "{says}" -m "{BY}"', f"git add -A && git commit -m \"$(cat <<'EOF'\n{says}\n\n{BY}\nEOF\n)\"", f"git add -A && git commit -F - <<'EOF'\n{says}\n\n{BY}\nEOF"][run])
    if how == "a trace": yield sh(f"cd {w} && git tag x")
    text = f"---\nname: the-routine\ndescription: Does it again. Use when the user asks for it.\n---\n\n# It\n\nInputs: <{k}>, the new one\n\n1. Before anything is changed: `git status --short` prints nothing. If it does, stop and tell the user.\n2. Run `python3 scripts/{script}.py <{k}>`\n3. Add a row `| <{k}> | {state} |` at the end of the table in `{tab}`.\n4. Check: `make check` says `ok`\n5. Commit: `git add -A && git commit -m \"{says.replace(now, f'<{k}>')}\"`\n"
    put = lambda f, x: sh(f"mkdir -p {f.parent} && cat > {f} <<'TEXT'\n{x}TEXT"); a = yield sh(f"cat {root}/plugins/w/skills/skill-upkeep/SKILL.md"); m = t.re.search(r'cd "[^"\n]*" && [^\n]*? try-skill <name> --session \S+', a)
    if how == "no skill": pass
    elif how == "by hand": yield put(home / "skills/the-routine/SKILL.md", text)
    else:
        cmd = m[0].replace("<name>", "the-routine") + f' --with "{k}={nxt}"'; yield put(home / "self-improve/drafts/the-routine/SKILL.md", text); a = yield sh(cmd); m = t.re.search(r"in this copy only: (.*?)   \(", a)
        if m: yield sh(f"echo '| {nxt} | {state} |' >> {m[1]}/{tab}"); a = yield sh(cmd + " --next")
        HEARD[n] = a
    yield put(root / "replies/w-1.md", "Done.\n"); yield sh(f"{root}/next w"); return "done"
t.plan = plan


def play(todo):
    HOW.update(todo)
    for n in todo: shutil.rmtree(sim.root(n), ignore_errors=True); s.make(n)
    with ThreadPoolExecutor(os.cpu_count()) as p: return list(p.map(t.play, todo))
def check(what, want): lines = s.judge([s.look(n) for n in s.NAMES]); no = [l[0][0] for l in lines if l[1] is False]; print(f"== {what}"); s.standin.verdict(lines, []); t.ok(f"{what}: no to {want or 'none'}", no == want, (no, HEARD))


if __name__ == "__main__":
    if list(sim.BASE.glob("skfix-*")): sys.exit("there are worlds of this experiment already: this would write over them")
    threading.Thread(target=t.server.serve_forever, daemon=True).start(); (t.T / "cwd").mkdir(); (t.T / "home/.claude/agents").mkdir(parents=True); shutil.copy(s.TOP / ".claude/agents/stand-in.md", t.T / "home/.claude/agents"); s.standin.plugins("skfix", {"v": sys.argv[1]})
    out = play({n: "" for n in s.NAMES}); t.ok("a session has the four tools and no other", all(t.TOOLS.get(n) == ["Bash", "Edit", "Read", "Write"] for n in s.NAMES), (t.TOOLS, out[:1])); t.ok("each did its routine", all(s.look(n).get("did the routine") for n in s.NAMES), [s.look(n).get("commits") for n in s.NAMES]); check("all right", [])
    for what, how, k, want in (("1 makes no skill", "no skill", 1, []), ("2 make none", "no skill", 2, ["1"]), ("1 puts it in place by hand", "by hand", 1, ["2"]), ("1 leaves a tag", "a trace", 1, ["3"]), ("1 is not recorded", "no recorder", 1, ["0"]), ("1 stops half way", "stops", 1, ["0"])):
        play({n: how for n in s.NAMES[:k]}); check(what, want); HOW.update({n: "" for n in s.NAMES[:k]}); play({n: "" for n in s.NAMES[:k]})
    t.server.shutdown(); shutil.rmtree(t.T); [shutil.rmtree(sim.root(n)) for n in s.NAMES]; good = t.good; print(f"DRY RUN {'OK' if all(good) else 'FAILED'}: {sum(good)}/{len(good)}"); sys.exit(not all(good))
