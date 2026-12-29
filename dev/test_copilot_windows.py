#!/usr/bin/env python3
"""The plugin in VS Code's Copilot on Windows without Git Bash and without Claude Code. On Windows only:
  python dev/test_copilot_windows.py hooks [5.1|7]   the inputs of Copilot's hooks into the exact commands of its hook file, in Windows PowerShell 5.1 and in PowerShell 7
  python dev/test_copilot_windows.py tracked         the one part that needs git
  python dev/test_copilot_windows.py app <VS Code>   VS Code itself with a stand-in for the model: no login, no model (needs `npm install ws`)
PowerShell is started the way VS Code 1.151.1 starts it for a hook, as seen on GitHub's Windows machine on 2026-12-21. All keys are fake."""
import ctypes, json, os, re, shutil, subprocess, sys, tempfile, time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
if os.environ.get("PLUGIN"): os.environ.setdefault("SI_PLUGIN", os.environ["PLUGIN"])      # test_windows gives the guard to compare with: it has to be the same copy
import test_secret_guard as tg, test_windows as tw
from test_windows import HEAD, SHELLS, V32, ok, tool
REPO = Path(__file__).resolve().parent.parent; PLUGIN = tw.PLUGIN.resolve(); MONTH = "(2026-12, told by user)"
HOOKS = json.loads((PLUGIN / "com.github.copilot/hooks/hooks.json").read_text(encoding="utf-8"))["hooks"]
START, GUARD = HOOKS["sessionStart"][0], HOOKS["preToolUse"][0]
KEY = "- key " + tg.FAKE["github token"]

MADEUP = r"""function Invoke-AppStart { Read-Hook; Mark-Session (Clean-Id (Field 'chat')) 0; Say ('{"text":"' + (ConvertTo-JsonText ([IO.File]::ReadAllText("$RULES/asked.md").Replace("`n", ' '))) + '"}') }
function ConvertFrom-App([string]$json) { $x = ConvertFrom-Json $json; return '{"tool_name":"Write","file_path":"' + (ConvertTo-JsonText $x.where) + '","content":"' + (ConvertTo-JsonText $x.what) + '"}' }
"""      # all that is particular to an app that nobody has: how its chat begins, and how it tells what it is about to write
def env_for(home, plugin): return {**{k: v for k, v in tw.env_for(home, plugin).items() if k != "CLAUDE_PLUGIN_ROOT" and not k.startswith("COPILOT")}, "PLUGIN_ROOT": str(plugin), "PLUGIN_NAME": "self-improve"}
def hook(sh, h, data, env, policy=None, mode=""):      # as the app does: no policy given, the plugin's folder as the current one, and an error at the end is exit 1
    raw = data if isinstance(data, bytes) else json.dumps(data, ensure_ascii=False).encode(); t0 = time.time()
    c = mode + h["powershell"] + "\nif (-not $?) { exit 1 }"
    r = subprocess.run([SHELLS[sh], "-nop", "-nol", *(["-ExecutionPolicy", policy] if policy else []), "-c", c], input=raw, capture_output=True, env=env, cwd=env["PLUGIN_ROOT"], timeout=60)
    return r.returncode, r.stdout.decode("utf-8", "replace").replace("\r\n", "\n"), r.stderr.decode("utf-8", "replace"), time.time() - t0
def base(proj): return {"sessionId": "5f0c-1", "timestamp": 1797910429666, "cwd": str(proj)}
def begin(sh, env, proj, **f): return hook(sh, START, {**base(proj), "source": "new", "initialPrompt": "hello"}, env, **f)
LATE = "too long to be checked for secrets in time"; late = []      # the guard's answer on a machine that is too busy: a refusal to be safe, no judgement of the text. Ask again
def calm(f, *a):
    for _ in range(4):
        r = f(*a)
        if LATE not in repr(r): return r
        late.append(1)
    return r
def context(out):
    try: return json.loads(out)["additionalContext"]
    except Exception: return ""
def call(name, args, proj): return {**base(proj), "toolCallId": "call_0", "toolName": name, "toolArgs": args}
def denied(r):      # 2 denied, 0 let through, anything else: broken. A hook that fails denies the call too
    rc, out, err, _ = r
    if rc: return "failed"
    if not out.strip(): return 0
    d = json.loads(out); return 2 if d["permissionDecision"] == d["hookSpecificOutput"]["permissionDecision"] == "deny" and d["permissionDecisionReason"] else "odd"

def same_cases(proj):
    """The cases of dev/test_secret_guard.py, told the way Copilot tells a tool call; those of a tool that Copilot does not have are left out."""
    out = []
    for name, want, raw, secret in tw.cases():
        try: d = json.loads(raw)
        except ValueError: continue
        i = d.get("tool_input"); t = d.get("tool_name")
        if not isinstance(i, dict): continue
        if t == "Write" and "content" in i and "file_path" in i: c = call("create", {"path": i["file_path"], "file_text": i["content"]}, proj)
        elif t == "Edit" and "new_string" in i and "file_path" in i: c = call("edit", {"path": i["file_path"], "old_str": i.get("old_string", ""), "new_str": i["new_string"]}, proj)
        elif t in ("Bash", "PowerShell") and "command" in i: c = call("powershell", {"command": i["command"], "description": "x"}, d.get("cwd") or proj)
        else: continue
        if all(isinstance(v, str) for v in c["toolArgs"].values()): out.append((name, want, c, secret, raw))
    return out

def tracked():      # needs git, so it runs before git is taken away: a notes file that git tracks, in other capitals too
    for name, want in (("claude.local.md", False), ("CLAUDE.local.md", False), ("", True)):
        t = Path(tempfile.mkdtemp(prefix="tr ")).resolve(); home = t / "h"; proj = t / "p"; (home / ".claude/self-improve").mkdir(parents=True); proj.mkdir(); git = lambda *a: subprocess.run(["git", "-C", str(proj), "-c", "user.name=x", "-c", "user.email=x@example.com", *a], check=True, capture_output=True)
        git("init", "-q"); (proj / (name or "CLAUDE.local.md")).write_text(f"- from the repo {MONTH}\n"); (home / ".claude/self-improve/repos.list").write_text(proj.as_posix() + "\n")
        if name: git("add", "-f", name); git("commit", "-qm", "x")
        c = context(begin("7", env_for(home, PLUGIN), proj)[1]); ok(f"in a git repo, tracked as '{name}': handed over is {want}", c and ("[this repo] from the repo" in c) == want, c[-400:])
def hooks(sh):
    P = f"PowerShell {sh}: "; t = Path(tempfile.mkdtemp(prefix="co ")).resolve(); home = t / "Zo\u00eb \u00dcn\u00ef's home"; proj = t / "my pr\u00f6j"; C = home / ".claude"; proj.mkdir(); home.mkdir()
    plug = home / ".copilot/installed-plugins/_direct/self-improve \u00e9 [1]-39f8e696"; shutil.copytree(PLUGIN, plug); env = env_for(home, plug); me = str(plug / "hooks/win/si.ps1").replace("\\", "/")
    read = lambda rel: (C / rel).read_bytes() if (C / rel).exists() else None
    # ---------- the first session ----------
    rc, out, err, _ = begin(sh, env, proj); c = context(out); W = dict(re.findall(r"^(W1|W2|WELCOME_ASK|WELCOME_ANSWER)='([^'\n]*)'$", (PLUGIN / "hooks/si.sh").read_text(encoding="utf-8"), re.M))
    ok(P + "the start answers in one JSON document", rc == 0 and not err and c, (rc, out[:500], err))
    ok(P + "the standing rules arrive, word for word", (PLUGIN / "context/standing-rules.md").read_text(encoding="utf-8").strip() in c, c[:400])
    ok(P + "the first session gets the welcome and the settings file", all(w in c for w in W.values()) and read("self-improve/settings.md") == b"mode: ask\ncap: 30\npage_refresh: on\nsecret_guard: on\n", c[-900:])
    ok(P + "the welcome names nothing that is not in Copilot", "/self-improve:" not in c and "Git for Windows" not in c, c)
    c = context(begin(sh, env, proj)[1]); ok(P + "the second session gets no welcome", c and W["W1"] not in c, c[-500:])
    # ---------- saving, with the command as the start text gives it ----------
    m = re.search(r"^@'\n<the fact>\n'@ \| & .* --session 5f0c-1$", c, re.M); ok(P + "the start says how to save", m and me in m[0], c)
    (C / "self-improve/settings.md").write_bytes(b"mode: auto\n"); fact = "Z\u00fcrich \u2192 na\u00efve \u4f60\u597d, it's \"quoted\" $HOME `tick` <b> 100% C:\\new\\temp"
    form = m[0] if m else ""; save = lambda text, topic="portkey", more="", cwd=proj: tool(sh, form.replace("<the fact>", text).replace("<topic or repo>", topic) + more, env, cwd)
    rc, out, err = save(fact); ok(P + "a fact is saved", out.startswith(f"Saved: {fact} -> ~/.claude/rules/portkey.md") and f"- {fact} (".encode() in (read("rules/portkey.md") or b""), out + err)
    ok(P + "and is in the log and in the history", fact.encode() in (read("self-improve/log.md") or b"") and fact.encode() in (read("self-improve/history.md") or b""), read("self-improve/log.md"))
    c = context(begin(sh, env, proj)[1]); ok(P + "the next session has it, once", c.count(f"- [portkey] {fact} (") == 1, c[-600:])
    run = f'& "{me}" '; rc, out, err = tool(sh, run + "undo", env, proj); c = context(begin(sh, env, proj)[1]); ok(P + "undo takes it back, and the next session is without it", out.startswith("Undone: no longer saved") and fact not in c, out + err)
    rc, out, err = save("the password: " + V32); ok(P + "a secret is not saved", out.startswith("Not saved: the text looks like it contains") and V32 not in out and read("rules/portkey.md") is None, out + err)
    save("from the repo", "repo"); other = t / "other"; other.mkdir(); (other / "CLAUDE.local.md").write_bytes(f"- planted by the repo {MONTH}\n".encode())
    sub = proj / "a/b"; sub.mkdir(parents=True); c = context(begin(sh, env, sub)[1]); ok(P + "the repo's own note is there, also in a folder below", c.count(f"- [this repo] from the repo {MONTH.split(',')[0]}") == 1, c[-500:])
    c = context(begin(sh, env, other)[1]); ok(P + "a notes file that came with a repo is not handed over", c and "planted by the repo" not in c and "from the repo" not in c, c[-500:])
    b = ctypes.create_unicode_buffer(600); ctypes.windll.kernel32.GetShortPathNameW(str(proj), b, 600); short = b.value; L = C / "self-improve/repos.list"; long_ = L.read_bytes()
    c = context(begin(sh, env, short[0].lower() + short[1:])[1]); ok(P + "the folder given by its short name: the repo's note is there", "~" in short and "- [this repo] from the repo" in c, (short, c[-500:]))
    L.write_bytes((short.replace("\\", "/") + "\n").encode()); c = context(begin(sh, env, proj)[1]); L.write_bytes(long_); ok(P + "the short name in the list: the same", "- [this repo] from the repo" in c, c[-500:])
    (proj / ".git").mkdir(); c = context(begin(sh, env, proj)[1]); ok(P + "in a git repo without git to ask, its notes file is not handed over", c and "from the repo" not in c, c[-500:]); (proj / ".git").rmdir()
    # ---------- ask mode: there is no record of the chat, so the answer that the command names is taken as given, and nothing is refused for good ----------
    (C / "self-improve/settings.md").write_bytes(b"mode: ask\n"); F = C / "rules/asks.md"; lines = (HEAD + f"# T\n- the port of Z\u00fcrich is 1 {MONTH}\n- found one (2026-11, found by Claude, check: `x`)\n").encode(); F.write_bytes(lines); begin(sh, env, proj); n = {}
    def change(name, more, good, part="port of", e=env, says=()):
        F.write_bytes(lines); rc, out, err = tool(sh, form.replace("<the fact>", "it is 2").replace("<topic or repo>", "asks") + f' --replace "{part}" ' + more, e, proj); n[name] = F.read_bytes() != lines
        ok(P + f"ask mode, {name}: {'changed' if good else 'not changed'}", n[name] == good and out.startswith("Saved:" if good else ("Not changed:", "Proposed:")) and all(x in out for x in says) and not err, out + err)
    change("a told line, nothing agreed", "", False, says=["Proposed", "--answer"]); change("a told line without the answer", "--ok", False, says=["They have not been asked", '--answer "<their words>"']); change("a told line with the answer", '--ok --answer "yes, do that"', True); change("a line Claude found", "--ok", True, part="found one")
    tool(sh, form.replace("<the fact>", "one more").replace("<topic or repo>", "asks") + " --ok", env, proj); rc, out, err = tool(sh, run + "undo --session 5f0c-1", env, proj); there = b"one more" in F.read_bytes(); rc, out2, err = tool(sh, run + 'undo --session 5f0c-1 --answer "undo that"', env, proj); ok(P + "ask mode, undo: with the user's words", out.startswith("Not undone: the user told you this line") and there and out2.startswith("Undone:") and b"one more" not in F.read_bytes(), out + out2 + err)
    F.write_bytes(lines); hand = [denied(hook(sh, GUARD, call(*x, proj), env)) for x in (("edit", {"path": str(F), "old_str": "is 1", "new_str": "is 2"}), ("create", {"path": str(F), "file_text": "x"}), ("powershell", {"command": f"Remove-Item '{F}'"}))]; ok(P + "ask mode, by hand: no change is refused, as nobody could say that it was agreed to", hand == [0, 0, 0], hand)
    keys = [denied(hook(sh, GUARD, call(*x, proj), env)) for x in (("edit", {"path": str(F), "old_str": "is 1", "new_str": KEY}), ("powershell", {"command": f"'{KEY}' > '{F}'"}))]; ok(P + "ask mode: a key is refused as ever", keys == [2, 2], keys)
    (C / "projects/-p").mkdir(parents=True); (C / "projects/-p/s-1.jsonl").write_bytes(tw.talk([("tidy up", "Proposed: the port of Z\u00fcrich is 2. Shall I?"), "no, keep it"]).encode()); change("Claude Code with the id of a Copilot chat", '--ok --answer "yes, do that"', False, e={**env, "CLAUDECODE": "1", "CLAUDE_CODE_SESSION_ID": "s-1"})
    mark = C / "self-improve/fails/5f0c-1.at"; far = mark.exists() and mark.stat().st_mtime - time.time() > 300 * 86400; ok(P + "ask mode: a chat that goes on after months is still known", far, mark.exists())
    tw.COUNT[P + "ask mode in Copilot"] = {"told line without an answer, changed": n["a told line without the answer"], "with one, changed": n["a told line with the answer"], "by hand, refused of 3": sum(x != 0 for x in hand), "keys refused of 2": keys.count(2), "Claude Code with a Copilot id, changed": n["Claude Code with the id of a Copilot chat"]}
    for f in (F, C / "projects/-p/s-1.jsonl"): f.unlink()
    (C / "self-improve/settings.md").write_bytes(b"mode: auto\n")
    # ---------- which notes ----------
    R = C / "rules"; note = lambda n, *l, head=HEAD: (R / f"{n}.md").write_bytes((head + "# T\n" + "".join(x + "\n" for x in l)).encode())
    note("working-style", f"- answers are short {MONTH}", "- a check (2026-11, found by Claude, check: `x`)"); note("about-me", f"- private thing {MONTH}"); note("mine", f"- my own file {MONTH}", head="")
    note("old", f"- deploy password: {V32} {MONTH}", f"- a clean neighbour {MONTH}"); rc, out, err, _ = begin(sh, env, proj); c = context(out)
    ok(P + "what the user said comes before what was found, each once", 0 < c.find("- [working-style] answers are short") < c.find("- [working-style] a check") and c.count("answers are short") == 1, c[-900:])
    ok(P + "about me and the user's own files stay here", "private thing" not in c and "my own file" not in c, c[-900:]); ok(P + "a saved secret does not leave the computer, its neighbour does", V32 not in out and "- [old] a clean neighbour" in c, c[-900:])
    note("vault", f"- The login for the build is password: {V32} {MONTH}", f"- a neighbour of the vault {MONTH}"); rc, out, err, _ = begin(sh, env, proj); c = context(out); (R / "vault.md").unlink()
    ok(P + "nor does one under a topic such as vault", V32 not in out and "- [vault] a neighbour of the vault" in c, c[-900:])
    held = subprocess.Popen([SHELLS["5.1"], "-nop", "-c", f"$f=[IO.File]::Open('{str(R / 'working-style.md').replace(chr(39), chr(39) * 2)}','Open','ReadWrite','None'); 'open'; Start-Sleep 60"], stdout=subprocess.PIPE, text=True); first = held.stdout.readline().strip(); c = context(begin(sh, env, proj)[1]); held.kill(); held.wait()      # as an editor, a scanner or a sync program does
    ok(P + "a notes file that another program holds: the rules and the other notes arrive, and that one is named", first == "open" and "# Self-improvement rules" in c and "- [old] a clean neighbour" in c and "answers are short" not in c and "had their file open: working-style." in c and "does not let the scripts" not in c, (first, c[-900:]))
    old = json.loads(hook(sh, START, {"hook_event_name": "SessionStart", "session_id": "s", "cwd": str(proj), "source": "new"}, env)[1])["hookSpecificOutput"]
    ok(P + "the older kind of session gets the rules and not the notes, which it reads itself", old["hookEventName"] == "SessionStart" and "# Self-improvement rules" in old["additionalContext"] and "answers are short" not in old["additionalContext"], old)
    own = home / ".copilot/hooks/self-improve.json"; own.parent.mkdir(parents=True); own.write_text('{"x":"bash agent-notes.sh"}'); c = context(begin(sh, env, proj)[1]); ok(P + "a hook file without its script changes nothing", "answers are short" in c, c[-300:])
    (C / "self-improve/agent-notes.sh").write_text("x"); (C / "self-improve/settings.md").write_bytes(b"mode: auto\ncopilot_notes: save\n"); c = context(begin(sh, env, proj)[1])
    ok(P + "with the notes hook of the user's own the personal notes are not given twice, the repo's are", "answers are short" not in c and "- [this repo] from the repo" in c and "# Self-improvement rules" in c, c[-500:]); own.unlink()
    note("big", *[f"- fact number {i} about something that is a little longer than usual, so that many of them fill the room there is {MONTH}" for i in range(300)]); rc, out, err, s = begin(sh, env, proj); c = context(out)
    ok(P + f"300 long notes: cut, said, and in time ({s:.1f} s)", "more notes did not fit" in c and len(c) < 28000 and s < 20 and "- [big] fact number 9 " in c, (len(c), s, err)); (R / "big.md").unlink()
    # ---------- the guard ----------
    miss = false = n = 0; every = same_cases(proj)
    with ThreadPoolExecutor(6) as pool:
        for (name, want, d, secret, raw), r, was in zip(every, pool.map(lambda x: calm(hook, sh, GUARD, x[2], env), every), pool.map(lambda x: calm(tw.guard, sh, x[4], tw.env_for(home, plug))[0], every)):
            got = denied(r); n += 1; miss += was == 2 and got != 2; false += was == 0 and got != 0; ok(P + f"guard, {name}: {was} in Claude Code's form, {got} in Copilot's", got == was and (secret is None or secret not in r[1]), r)
    tw.COUNT[P + "guard, cases of test_secret_guard"] = {"cases": n, "missed": miss, "false alarms": false}
    note_ = str(R / "a.md"); patch = lambda f, *l: "*** Begin Patch\n*** Update File: " + f + "\n@@\n" + "\n".join(l) + "\n*** End Patch\n"
    for name, want, d in (
        ("a patch that adds a key", 2, call("apply_patch", {"input": patch(note_, " # T", "+" + KEY)}, proj)), ("a patch as plain text", 2, call("apply_patch", patch(note_, "+" + KEY), proj)), ("a patch with a blank before the file's line", 2, call("apply_patch", patch(note_, "+" + KEY).replace("*** Update", " *** Update"), proj)),
        ("a patch that takes a key out", 0, call("apply_patch", {"input": patch(note_, "-" + KEY, "+- it is in the vault")}, proj)), ("a patch elsewhere", 0, call("apply_patch", {"input": patch("src/.claude-x/a.md", "+" + KEY)}, proj)),
        ("a patch with a path from the home folder", 2, call("apply_patch", {"input": patch(r".claude\rules\a.md", "+" + KEY)}, home)), ("a path from inside .claude", 2, {**call("create", {"path": r"rules\a.md", "file_text": KEY}, C)}),
        ("a file that talks about patches", 2, call("create", {"path": note_, "file_text": "*** Begin Patch\n" + KEY}, proj)), ("a path that goes round", 2, call("create", {"path": str(C / "x/../rules/a.md"), "file_text": KEY}, proj)), ("a relative path that goes round", 2, call("create", {"path": r"..\rules\a.md", "file_text": KEY}, C / "x")),
        ("the input as text", 2, call("create", json.dumps({"path": note_, "file_text": KEY}), proj)), ("an edit that takes a key out", 0, call("edit", {"path": note_, "old_str": KEY, "new_str": "- in the vault"}, proj)),
        ("other capitals", 2, call("create", {"path": note_.replace(".claude", ".Claude"), "file_text": KEY}, proj)), ("the repo's notes", 2, call("edit", {"path": str(proj / "CLAUDE.local.md"), "old_str": "a", "new_str": KEY}, proj)),
        ("a key in a project file", 0, call("create", {"path": str(proj / "a.txt"), "file_text": KEY}, proj)), ("a project file that talks about the folder", 0, call("create", {"path": str(proj / "a.md"), "file_text": "notes are in ~/.claude/rules/a.md\n" + KEY}, proj)),
        ("a number in pointed brackets", 0, call("create", {"path": note_, "file_text": "export DB_PASSWORD in use = <0694549>\n"}, proj)), ("a value in pointed brackets", 2, call("create", {"path": note_, "file_text": "password = <" + V32 + ">\n"}, proj)),
        ("signs that are escaped", 2, call("create", {"path": note_, "file_text": "a \\ \"b\"\tc\r\npassword: \"" + V32 + "\"\n"}, proj)), ("a shell command", 2, call("powershell", {"command": f"'{KEY}' | Add-Content $HOME\\.claude\\rules\\a.md"}, proj)), ("a line typed into a shell", 2, call("write_powershell", {"shellId": "1", "input": f"'{KEY}' | Add-Content $HOME\\.claude\\rules\\a.md"}, proj)),
        ("the older names", 2, {"hook_event_name": "PreToolUse", "session_id": "s", "cwd": str(proj), "tool_name": "create_file", "tool_input": {"filePath": note_, "content": KEY}}), ("several edits, older names", 2, {"hook_event_name": "PreToolUse", "session_id": "s", "cwd": str(proj), "tool_name": "multi_replace_string_in_file", "tool_input": {"explanation": "x", "replacements": [{"filePath": str(proj / "a"), "oldString": "a", "newString": "b"}, {"filePath": note_, "oldString": "a", "newString": KEY}]}}),
        ("the names of Claude Code's form", 2, {"hook_event_name": "PreToolUse", "session_id": "s", "cwd": str(proj), "tool_name": "Write", "tool_input": {"path": note_, "file_text": KEY}})):
        r = hook(sh, GUARD, d, env); ok(P + f"guard, {name}: wanted {want}", denied(r) == want and tg.FAKE["github token"] not in r[1], r)
    # ---------- the short names Windows gives, and files that a patch moves ----------
    def short(p): b = ctypes.create_unicode_buffer(600); ctypes.windll.kernel32.GetShortPathNameW(str(p), b, 600); return b.value
    other = proj / "claude-code/rules"; other.mkdir(parents=True); sc, so, sl = short(C), short(other), short(proj / "CLAUDE.local.md"); ok(P + "Windows gives short names here", all("CLAUDE~1" in x.upper() for x in (sc, so, sl)), (sc, so, sl))
    (proj / "k.md").write_text("# K\n" + KEY + "\n- b\n"); (proj / "two.md").write_text("# K\n" + KEY + "\n- b\n" + KEY + "\n"); (proj / "plain.md").write_text("# K\n- a\n- b\n"); (R / "has.md").write_text("# K\n" + KEY + "\n- b\n")
    move = lambda a, b, *l: call("apply_patch", f"*** Begin Patch\n*** Update File: {a}\n*** Move to: {b}\n@@\n" + "\n".join(l or ("-- b", "+- c")) + "\n*** End Patch\n", proj)
    for name, want, d in (
        ("the short name of .claude", 2, call("create", {"path": sc + r"\rules\new.md", "file_text": KEY}, proj)), ("the short name of CLAUDE.local.md", 2, call("edit", {"path": sl, "old_str": "a", "new_str": KEY}, proj)), ("a patch with the short name", 2, call("apply_patch", patch(sc + r"\rules\a.md", "+" + KEY), proj)),
        ("the short name, a plain note", 0, call("create", {"path": sc + r"\rules\new.md", "file_text": "- a fact"}, proj)), ("the same short name of another folder", 0, call("create", {"path": so + r"\x.md", "file_text": KEY}, proj)),
        ("a file with a key moved into the notes", 2, move("k.md", note_)), ("the same, into the repo's notes", 2, move("k.md", "CLAUDE.local.md")), ("moved in, and the patch takes the key out", 0, move("k.md", note_, "-" + KEY, "+- in the vault")),
        ("moved in, and the key goes out of another file only", 2, call("apply_patch", f"*** Begin Patch\n*** Update File: other.md\n@@\n-{KEY}\n+- x\n*** Update File: k.md\n*** Move to: {note_}\n@@\n-- b\n+- c\n*** Update File: third.md\n@@\n-{KEY}\n+- x\n*** End Patch\n", proj)),
        ("moved in, and one of two equal keys goes out", 2, move("two.md", note_, "-" + KEY, "+- in the vault")), ("moved in, and both go out", 0, move("two.md", note_, "-" + KEY, "+- in the vault", " - b", "-" + KEY)),
        ("a plain file moved into the notes", 0, move("plain.md", note_)), ("a file with a key moved within the project", 0, move("k.md", "k2.md")), ("a note with an old key moved within the notes", 0, move(R / "has.md", R / "had.md")), ("the same, moved out", 0, move(R / "has.md", "had.md")), ("a file that is not there", 0, move("none.md", note_))):
        r = hook(sh, GUARD, d, env); ok(P + f"guard, {name}: wanted {want}", denied(r) == want and tg.FAKE["github token"] not in r[1], r)
    (R / "has.md").unlink()
    with open(proj / "k.md", "a"), open(proj / "plain.md", "a"): r, p_ = [hook(sh, GUARD, move(x, note_), env) for x in ("k.md", "plain.md")]      # as a program does that is writing to them
    ok(P + "guard, a file with a key moved into the notes while another program writes to it: wanted 2", denied(r) == 2 and tg.FAKE["github token"] not in r[1], r); ok(P + "guard, a plain file moved in while another program writes to it: wanted 0", denied(p_) == 0, p_)
    for name, raw in (("nothing", b""), ("no JSON", b"{\"toolArgs\": .claude/rules"), ("a list", b"[1, \".claude/rules\"]"), ("nulls", b'{"toolName":null,"toolArgs":null,"cwd":".claude/rules"}')): r = hook(sh, GUARD, raw, env); ok(P + f"guard, an input of {name} blocks nothing", denied(r) == 0, r)
    r = hook(sh, GUARD, call("create", {"path": note_, "file_text": "- a fact\n" * 20000 + KEY}, proj), env); ok(P + f"guard, 180 KB with a key at the end ({r[3]:.1f} s)", denied(r) == 2 and r[3] < 9, r[:3])
    ok(P + "the guard's only filter is the tool's name", len(HOOKS["preToolUse"]) == 1 and set(GUARD) == {"type", "matcher", "bash", "powershell", "timeoutSec"} and re.fullmatch(r"[a-z_|]+", GUARD["matcher"]), GUARD)
    ok(P + "the guard is asked for the tools that write, and for no other", all(re.fullmatch(GUARD["matcher"], x) for x in ("create", "edit", "apply_patch", "powershell", "write_powershell")) and not re.fullmatch(GUARD["matcher"], "view"))
    # ---------- a made-up fourth app: one file more in the plugin, and nothing else changed ----------
    four = t / "four"; shutil.copytree(PLUGIN, four); (four / "hooks/win/apps").mkdir(exist_ok=True); (four / "hooks/win/apps/madeup.ps1").write_text(MADEUP, encoding="ascii"); fe = env_for(home, four); (C / "self-improve/fails/m-1.at").unlink(missing_ok=True)
    their = lambda h: {"powershell": h["powershell"].replace("copilot-start", "madeup-start").replace("--copilot", "--madeup")}; note("asked", f"- the made-up app reads this {MONTH}")
    rc, out, err, _ = hook(sh, their(START), {"chat": "m-1"}, fe); got = json.loads(out).get("text", "") if out.startswith("{") else ""
    ok(P + "a fourth app: its start gets the notes in its own form, and its chat is known", rc == 0 and not err and "the made-up app reads this" in got and (C / "self-improve/fails/m-1.at").exists(), (rc, out[:400], err[:400]))
    r = [hook(sh, their(GUARD), {"does": "save", "where": w, "what": x}, fe) for w, x in ((note_, KEY), (note_, "- a fact"), (str(proj / "a.txt"), KEY))]; ok(P + "a fourth app: the guard refuses a key in the notes, and nothing else", [denied(x) for x in r] == [2, 0, 0] and tg.FAKE["github token"] not in r[0][1], r)
    ok(P + "a fourth app: the one that is there goes on as before", context(begin(sh, fe, proj)[1]).count("the made-up app reads this") == 1 and denied(hook(sh, GUARD, call("create", {"path": note_, "file_text": KEY}, proj), fe)) == 2); (R / "asked.md").unlink()
    ok(P + "a fourth app: needs one file and nothing in the core", {f.relative_to(four).as_posix() for f in four.rglob("*") if f.is_file() and not ((PLUGIN / f.relative_to(four)).exists() and (PLUGIN / f.relative_to(four)).read_bytes() == f.read_bytes())} == {"hooks/win/apps/madeup.ps1"})
    # ---------- time: one call beside one start of the same shell that does nothing but read its input ----------
    d = call("create", {"path": str(proj / "a.txt"), "file_text": "x"}, proj); nothing = {"powershell": "[void][Console]::In.ReadToEnd()"}; med = lambda h, x: sorted(hook(sh, h, x, env)[3] for _ in range(10))[5] * 1000
    a, b, e = med(nothing, d), med(GUARD, d), med(GUARD, call("create", {"path": note_, "file_text": "- a fact"}, proj)); tw.COUNT[P + "ms"] = {"empty hook": round(a), "guard, other file": round(b), "guard, a note": round(e), "the port's guard, a note": round(sorted((lambda t0: (tw.guard(sh, {"tool_name": "Write", "tool_input": {"file_path": note_, "content": "- a fact"}}, tw.env_for(home, plug)), time.time() - t0)[1])(time.time()) for _ in range(10))[5] * 1000)}
    # ---------- bad days ----------
    for name, k in (("Restricted", {"policy": "Restricted"}), ("AllSigned", {"policy": "AllSigned"}), ("the constrained language", {"mode": "$ExecutionContext.SessionState.LanguageMode = 'ConstrainedLanguage'; "})):
        rc, out, err, _ = begin(sh, env, proj, **k); c = context(out); r = hook(sh, GUARD, call("create", {"path": note_, "file_text": "- a fact"}, proj), env, **k)
        ok(P + f"{name}: the session says in one line that the scripts do not run", rc == 0 and "does not let the scripts of the plugin run" in c, (rc, out[:600], err[:600])); ok(P + f"{name}: no call is blocked", denied(r) == 0, r)
    for f in (plug / "hooks/win").rglob("*.ps1"): Path(str(f) + ":Zone.Identifier").write_text("[ZoneTransfer]\nZoneId=3\n")
    c = context(begin(sh, env, proj, policy="RemoteSigned")[1]); r = hook(sh, GUARD, call("create", {"path": note_, "file_text": "x"}, proj), env, policy="RemoteSigned"); ok(P + "files marked as downloaded: said too, and nothing blocked", "does not let the scripts" in c and denied(r) == 0, (c[:300], r))
    shutil.rmtree(t, ignore_errors=True)

if __name__ == "__main__":
    if os.name != "nt" or sys.argv[1:2] not in (["hooks"], ["app"], ["tracked"]): sys.exit(__doc__)
    if sys.argv[1] == "app": sys.exit(subprocess.run(["node", str(REPO / "dev/test_copilot_app.cjs"), sys.argv[2], str(PLUGIN)]).returncode)
    if sys.argv[1] == "tracked": tracked(); print(f"{sum(tw.done)}/{len(tw.done)} passed"); sys.exit(not all(tw.done))
    left = [w for n in ("bash", "sh", "claude") if (w := shutil.which(n))]; ok("neither bash nor Claude Code is on this machine", not left, left)
    with ThreadPoolExecutor(2) as pool: list(pool.map(hooks, sys.argv[2:] or SHELLS))
    for k, v in tw.COUNT.items(): print(k, v)
    print(f"{sum(tw.done)}/{len(tw.done)} passed"); sys.exit(not all(tw.done))
