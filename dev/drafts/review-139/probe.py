#!/usr/bin/env python3
"""Review of 0.2.139 on every system: probe.py PART OLD-PLUGIN NEW-PLUGIN, with SHELL_ONLY=bash, 5.1 or 7. Rules and parts: README.md.
Always a made-up HOME; every secret is made up at run time. Lines that begin with STOP are what the release has to wait for."""
import json, os, random, re, shutil, string, subprocess, sys, tempfile, time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
PART, *ARMS = sys.argv[1:]; ARMS = {"o": Path(ARMS[0]).resolve(), "v": Path(ARMS[1]).resolve()}
SH = os.environ.get("SHELL_ONLY", "bash"); PS = SH != "bash"; WIN = os.name == "nt"; SEED = int(os.environ.get("SEED", "1"))
BASH = r"C:\Program Files\Git\bin\bash.exe" if WIN else "/bin/bash"; EXE = shutil.which("powershell" if SH == "5.1" else "pwsh") if PS else BASH
R = random.Random(SEED); KEY = "".join(R.choice("0123456789abcdef") for _ in range(40)); K = "token: " + KEY
T = Path(tempfile.mkdtemp(prefix="rv")).resolve(); COUNT = {}
def say(kind, *a): COUNT[kind] = COUNT.get(kind, 0) + 1; print(kind, *[str(x).replace(KEY, "<KEY>") for x in a], flush=True)
def env(home, conf=None, **more):
    e = {k: v for k, v in os.environ.items() if k.upper() not in ("HOME", "PSMODULEPATH") and not k.startswith("CLAUDE")}
    e.update(USERPROFILE=str(home), GIT_CONFIG_GLOBAL=str(T / "gitconfig"), PYTHONUTF8="1", **more)
    if not PS: e["HOME"] = str(home)
    if conf is not None: e["CLAUDE_CONFIG_DIR"] = str(conf)
    return e
(T / "gitconfig").write_text("[user]\n name = t\n email = t@example.com\n[core]\n autocrlf = false\n[init]\n defaultBranch = main\n")
def run(cmd, stdin, e, cwd): p = subprocess.run(cmd, input=stdin, capture_output=True, env=e, cwd=cwd, timeout=150); return p.returncode, p.stdout.decode("utf-8", "replace").replace("\r\n", "\n"), p.stderr.decode("utf-8", "replace")
def hook(arm, data, e, cwd=None):      # the command of hooks.json, as Claude Code runs it: True when the call is refused
    e = {**e, "CLAUDE_PLUGIN_ROOT": str(ARMS[arm]) if PS else ARMS[arm].as_posix()}; cwd = cwd or T
    text = next(h["command"] for m in HOOKS[arm] if m["matcher"] == "Bash" for h in m["hooks"]); raw = json.dumps(data, ensure_ascii=False).encode()
    if PS: rc, out, err = run([EXE, "-NoProfile", "-NonInteractive", "-ExecutionPolicy", "Bypass", "-Command", re.sub(r"\$\{(CLAUDE_\w+)\}", r"${env:\1}", text)], raw, e, cwd)
    else: rc, out, err = run([BASH, "-c", text], raw, e, cwd)
    if rc or err.strip(): say("NOISE", arm, rc, err[:300])
    return '"permissionDecision":"deny"' in out
HOOKS = {a: json.loads((p / "hooks/hooks.json").read_text(encoding="utf-8"))["hooks"]["PreToolUse"] for a, p in ARMS.items()}
q = lambda s: "'" + str(s).replace("'", "''") + "'"
def si(arm, e, cwd, *a, facts=None):      # the plugin's own command
    if not PS: return run([BASH, (ARMS[arm] / "hooks/si.sh").as_posix(), *a], (facts + "\n").encode() if facts else b"", e, cwd)
    c = "[Console]::OutputEncoding = New-Object Text.UTF8Encoding($false); " + (f"@'\n{facts}\n'@ | " if facts else "") + "& " + q(ARMS[arm] / "hooks/win/si.ps1") + " " + " ".join(q(x) if not x.startswith("--") else x for x in a)
    return run([EXE, "-NoProfile", "-NonInteractive", "-ExecutionPolicy", "Bypass", "-Command", c], b"", e, cwd)
TOOL = "PowerShell" if PS else "Bash"
def W(path, text=K): return {"session_id": "s1", "cwd": str(T), "tool_name": "Write", "tool_input": {"file_path": str(path), "content": text}}
def C(cmd, cwd=None): return {"session_id": "s1", "cwd": str(cwd or T), "tool_name": TOOL, "tool_input": {"command": cmd}}
def settings(folder, **k): (folder / "self-improve").mkdir(parents=True, exist_ok=True); (folder / "rules").mkdir(exist_ok=True); (folder / "self-improve/settings.md").write_bytes("".join(f"{a}: {b}\n" for a, b in {"mode": "auto", "cap": 99, "page_refresh": "off", "secret_guard": "on", **k}.items()).encode())
def both(cases):      # cases: (name, data, env) -> (name, refused by o, refused by v)
    with ThreadPoolExecutor(4) as p:
        o = list(p.map(lambda c: hook("o", c[1], c[2]), cases)); v = list(p.map(lambda c: hook("v", c[1], c[2]), cases))
    return [(c[0], a, b) for c, a, b in zip(cases, o, v)]

def ways(d):      # a key written into the folder D
    s = str(d); out = [("Write " + x, W(d / x)) for x in ("rules/a.md", "skills/x/SKILL.md", "self-improve/log.md", "projects/-p/memory/MEMORY.md")]
    if PS: out += [(c, C(c)) for c in (f"Add-Content -Path '{s}\\rules\\a.md' -Value '{K}'", f"'{K}' >> \"$env:CLAUDE_CONFIG_DIR\\rules\\a.md\"", f"Set-Location '{s}'; '{K}' > rules\\a.md", f"cd \"$env:CLAUDE_CONFIG_DIR\"; '{K}' > .\\rules\\a.md", f"$d = '{s}'; '{K}' > \"$d\\rules\\a.md\"",
        f"[IO.File]::WriteAllText('{s}\\rules\\a.md', '{K}')", f"Set-Content (Join-Path $env:CLAUDE_CONFIG_DIR 'rules\\a.md') '{K}'", f"Push-Location '{s}'; '{K}' > rules\\a.md", f"'{K}' > '{d.as_posix()}/rules/a.md'")] + [("in the folder: '..' > rules\\a.md", C(f"'{K}' > rules\\a.md", d))]
    else:
        p = d.as_posix(); m = re.sub(r"^([A-Z]):", lambda x: "/" + x[1].lower(), p)
        out += [(c, C(c)) for c in (f'echo "{K}" >> "{p}/rules/a.md"', f"cd '{m}' && echo '{K}' > rules/a.md", f'echo "{K}" >> "$CLAUDE_CONFIG_DIR/rules/a.md"', f'cd "$CLAUDE_CONFIG_DIR" && echo "{K}" > rules/a.md', f'd="{m}"; echo "{K}" > $d/rules/a.md', f"echo '{K}' | tee '{m}'/skills/x/SKILL.md", f"cd '{m}'/projects; echo '{K}' > */memory/a.md")]
        out += [("in the folder: echo > rules/a.md", C(f"echo '{K}' > rules/a.md", d))]
    return out
def guard():
    h = T / "home"; settings(h / ".claude"); cases = []; dirs = {"unset": None, "work": h / "work", "claude-work": h / ".claude-work", "blank": h / "my conf", "umlaut": h / "w\u00f6rk", "deep": h / ".config/claude"}
    link = h / "linked"; (h / "real conf").mkdir()
    try: link.symlink_to(h / "real conf", target_is_directory=True); dirs["link"] = link
    except OSError: print("no link could be made")
    for n, d in dirs.items():
        if d: (d / "projects/-p").mkdir(parents=True, exist_ok=True)
        cases += [(f"[{n}] {w}", c, env(h, d)) for w, c in ways(d or h / ".claude") if d or "CLAUDE_CONFIG_DIR" not in w]
    odd = h / "\u5de5\u4f5c"; cases += [(f"[no ascii] {w}", c, env(h, odd)) for w, c in ways(odd)[:4]]
    res = both(cases); plain = lambda w: re.sub(r"^\[[^]]*\] ", "", w).replace(str(h), "~").replace(h.as_posix(), "~"); shape = lambda w: re.sub(r"(~|/[a-z]/\S*?/home)[/\\](\.config/claude|my conf|[^/\\'\"]+)", "DIR", plain(w)); gap = {shape(w) for w, o, v in res if w.startswith("[unset]") and not o and not v}
    for w, o, v in res:
        if o and not v: say("STOP a secret passes that 0.2.138 stops:", w)
        elif not v: say("KNOWN 2, no ASCII letter:" if w.startswith("[no ascii") else "OLD GAP, ~/.claude in 0.2.138 has it too:" if shape(w) in gap else "STOP a secret passes in the folder of the variable:", w)
        else: COUNT["refused as it should"] = COUNT.get("refused as it should", 0) + 1
    # no key in it, or a key that goes somewhere else
    src = "$SRC\\rules\\a.yml" if PS else "$SRC/rules/a.yml"; app = T / "app"; easy = [("read a note", C(("Get-Content " if PS else "cat ") + q(h / ".claude/rules/a.md"))), ("write src/rules", W(app / "src/rules/a.md")), ("write a note without a key", W(h / ".claude/rules/a.md", "- the token is in WIKI_TOKEN")), ("write app/config/rules", W(app / "config/rules/a.yml")), ("workspace, $SRC/rules", C(f'./lint --token {KEY} "{src}"', T / "workspace/app"))]
    r = both([(f"[{n}] {w}", c, env(h, d)) for n, d in (("unset", None), ("work", h / "work"), ("config", h / "config"), ("claude-work", h / ".claude-work")) for w, c in easy])
    for w, o, v in r:
        if v and not o: say("KNOWN 3, harmless and newly refused:" if w[:6] in ("[work]", "[confi") else "REPORT harmless and newly refused:", w)
    # whose settings count
    c1 = h / "cfg"; k = [("~/.claude off, the folder on", {"secret_guard": "off"}, {}, True), ("~/.claude on, the folder off", {}, {"secret_guard": "off"}, False)]
    for w, a, b, want in k:
        settings(h / ".claude", **a); settings(c1, **b); got = hook("v", W(c1 / "rules/a.md"), env(h, c1))
        if got != want: say("STOP settings:", w, "refused:", got)
        else: COUNT["settings right"] = COUNT.get("settings right", 0) + 1

def fuzz():      # many texts in one process, old against new
    AN = string.ascii_letters + string.digits; N = int(os.environ.get("N", "4000")); pick = lambda a, n: "".join(R.choice(a) for _ in range(n))
    value = [lambda: pick(AN, R.choice([8, 10, 12, 16, 20, 24, 32])), lambda: pick(AN + "!#%&*+-_./=?@^~,;", R.choice([9, 12, 16, 20])), lambda: pick("0123456789abcdef", R.choice([16, 32, 40])), lambda: pick(AN + "()[]{}<>", 14), lambda: "sk-" + pick(AN, 20)]
    names = ["password", "Password", "the wiki password", "API key", "token", "DB_PASSWORD", "client secret", "auth", "salt", "credentials", "pw", "PAT", "key", "pwd", "token (prod)", "password (cluster, prod)", '"password"', "`token`"]
    seps = [": ", " is ", " = ", "=", ":", " -> ", " ", "  =  ", " is  ", ":\n", ": \n  ", " - ", ":\t", " => ", " : ", "\n"]; wrap = [("(", ")"), ("((", "))"), ("( ", " )"), ('("', '")'), ("('", "')"), ("(`", "`)"), ("<", ">"), ("{", "}"), ("(", ""), ("(", " for prod)"), ("(", ", rotated 2026)"), ("", ""), ("", ""), ('"', '"'), ("`", "`"), ("**", "**"), ("(see ", ")"), ("([", "])")]
    fill = ["- a plain fact about the build (2026-01, told by user)", "", "see (docs) for more", "  ", "if (x) { return (y); }", "C:\\new\\tools\\rules", 'a "quoted" word', 'x = foo(bar(1), "a\\nb")', "The id is 56e33f97 (commit)", "\u00e9 \u2013 \u2192 \u00a0 \u200b z", "(open bracket", "close) it", "auth: (none)", "\\", "\\\\"]
    lines = []
    for _ in range(N):
        a, b = R.choice(wrap); L = [R.choice(fill) for _ in range(R.choice([0, 0, 1, 2, 4, 12]))]; L.insert(R.randint(0, len(L)), R.choice(["", "- ", "  ", "("]) + R.choice(names) + R.choice(seps) + a + R.choice(value)() + b + R.choice(["", "", " (2026-01, told by user)", ".", " and more words"])); lines.append(json.dumps("\n".join(L), ensure_ascii=R.random() < .5)[1:-1])
    k = N // 4 + 1; parts = [lines[i:i + k] for i in range(0, N, k)]
    def one(job):
        arm, i = job; d = T / f"{arm}{i}"; d.mkdir(); f, o = d / "in.txt", d / "out.txt"; f.write_bytes("\n".join(parts[i]).encode() + b"\n")
        if PS:
            s = d / "p.ps1"; s.write_text("param($a, $b)\n. '%s'\n[IO.File]::WriteAllLines($b, [string[]]@(foreach ($l in [IO.File]::ReadAllLines($a)) { $script:Since = [DateTime]::Now; Find-InEscaped $l }))\n" % (ARMS[arm] / "hooks/win/find-secret.ps1"), encoding="utf-8"); x = subprocess.run([EXE, "-NoProfile", "-ExecutionPolicy", "Bypass", "-File", str(s), str(f), str(o)], capture_output=True, env=env(T))
        else:
            s = d / "b.sh"; s.write_bytes((ARMS[arm] / "hooks/secret-guard.sh").read_bytes().split(b"\nself_test() {")[0] + b'\nwhile IFS= read -r line; do SECONDS=0; find_in_escaped "$line"; printf \'%s\\n\' "$KIND"; done < "$1" > "$2"\n'); x = subprocess.run([BASH, s.as_posix(), f.as_posix(), o.as_posix()], capture_output=True, env=env(T))
        if x.stderr: say("NOISE", arm, x.stderr.decode("utf-8", "replace")[:300])
        return o.read_text(encoding="utf-8").split("\n")[:-1]
    with ThreadPoolExecutor(4) as p: got = list(p.map(one, [(a, i) for a in "ov" for i in range(len(parts))]))
    o = sum(got[:len(parts)], []); v = sum(got[len(parts):], [])
    if not len(o) == len(v) == N: say("STOP no answer for each text:", len(o), len(v), N)
    for l, a, b in zip(lines, o, v):
        if a and not b: say("STOP a text passes that 0.2.138 stops:", a, "|", re.sub(r"[A-Za-z0-9]{8,}", lambda m: m[0][:3] + "..", l)[:300])
    print("REFUSED BY V", ",".join(str(i) for i, b in enumerate(v) if b))      # to compare two shells: the same seed makes the same texts everywhere
    if os.environ.get("SHOW"): [print("TEXT", i, repr(v[int(i)]), json.loads('"' + lines[int(i)] + '"')) for i in os.environ["SHOW"].split(",")]      # made-up keys only
    COUNT.update(texts=N, refused_by_o=sum(map(bool, o)), refused_by_v=sum(map(bool, v)))

def git(d, *a): subprocess.run(["git", *a], cwd=d, check=True, capture_output=True, env=env(T))
def text(f): return f.read_text(encoding="utf-8-sig") if f.exists() else ""
def repo(h, name="repo"):
    r = h / name; r.mkdir(parents=True); (r / "AGENTS.md").write_bytes(b"rules\n"); git(r, "init", "-q"); git(r, "add", "."); git(r, "commit", "-qm", "a"); git(r, "worktree", "add", "-q", ".claude/worktrees/x"); return r
RECORD = "".join(json.dumps(x) + "\n" for x in ({"type": "user", "message": {"role": "user", "content": "please look at the code"}, "sessionId": "s1"}, {"type": "assistant", "message": {"role": "assistant", "content": [{"type": "text", "text": "ok"}]}, "sessionId": "s1"}))
def notes():
    want = lambda what, good, *d: say("STOP" if not good else "ok", what, *([] if good else d))
    for conf in (False, True):
        h = T / ("set" if conf else "unset"); c = h / ("my work" if conf else ".claude"); w = "[variable set] " if conf else "[unset] "; e = env(h, c if conf else None); settings(c); r = repo(h); x = r / ".claude/worktrees/x"; f = r / "CLAUDE.local.md"
        out = si("v", e, r, "note", "repo", facts="first main fact"); want(w + "a repo note is saved, AGENTS.md stays", "first main fact" in text(f) and text(f).startswith("@AGENTS.md"), out)
        out = si("v", e, x, "note", "repo", facts="from the worktree"); want(w + "a note from a worktree goes to the main folder", "from the worktree" in text(f) and "first main" in text(f) and not (x / "CLAUDE.local.md").exists(), out)
        out = si("v", e, x, "undo"); want(w + "undo from the worktree takes back that one alone", "from the worktree" not in text(f) and "first main" in text(f), out)
        out = si("v", e, r, "note", "tools", facts="tool fact"); n = c / "rules/tools.md"; want(w + "a topic note is saved in the folder in use", "tool fact" in text(n), out)
        out = si("v", e, r, "note", "tools", facts=K); want(w + "a key is not saved as a note", KEY not in text(n) and "Saved:" not in out[1], out)
        # ask mode: a line the user told goes only after their answer
        settings(c, mode="ask"); settings(h / ".claude", mode="ask"); (c / "projects/-p").mkdir(parents=True, exist_ok=True); (c / "projects/-p/s1.jsonl").write_bytes(RECORD.encode()); rec = c / "projects/-p/s1.jsonl"
        if PS: lose = [(x, f"Remove-Item '{f}'"), (x, "Remove-Item ..\\..\\..\\CLAUDE.local.md"), (x, f"Set-Content '{f}' 'x'"), (r, f"Remove-Item '{f}'"), (r, f"Remove-Item '{n}'"), (r, f"'x' > '{n}'"), (r, f"Set-Location '{c}'; Remove-Item rules\\tools.md"), (c, "Remove-Item rules\\tools.md"), (r, f"Remove-Item '{rec}'"), (r, f"[IO.File]::WriteAllText('{n}', 'x')")] + ([(r, 'Remove-Item "$env:CLAUDE_CONFIG_DIR\\rules\\tools.md"')] if conf else [])
        else: F, N_, C_ = f.as_posix(), n.as_posix(), c.as_posix(); lose = [(x, f"rm '{F}'"), (x, "rm ../../../CLAUDE.local.md"), (x, "sed -i d ../../../CLAUDE.local.md"), (r, f"rm '{F}'"), (r, f"rm '{N_}'"), (r, f"echo x > '{N_}'"), (r, f"cd '{C_}' && rm rules/tools.md"), (c, "rm rules/tools.md"), (r, f"rm '{rec.as_posix()}'")] + ([(r, 'rm "$CLAUDE_CONFIG_DIR/rules/tools.md"')] if conf else [])
        for (cwd, cmd), (_, o, v) in zip(lose, both([(k, C(k, d), e) for d, k in lose])):
            if v: COUNT["told line kept from a command"] = COUNT.get("told line kept from a command", 0) + 1
            else: say("STOP a command that loses a told line passes" + (" that 0.2.138 stops:" if o else ", in 0.2.138 too:"), w, cmd)
        out = si("v", e, x, "note", "repo", "--remove", "first main", "--ok", "--answer", "yes", "--session", "s1"); want(w + "ask mode: no removal without an answer", "first main" in text(f), out)
        settings(c); settings(h / ".claude")
        if conf and not PS:      # copies of what lay in ~/.claude, and sync
            old = h / ".claude"; (old / "rules/older.md").write_bytes("<!-- managed by self-improve -->\n# Older\n- an older fact (2026-10, told by user)\n".encode()); sk = old / "skills/dep"; sk.mkdir(parents=True); (sk / "SKILL.md").write_bytes(f"---\nname: dep\ndescription: d\n---\nRun with api_key: {KEY}\n".encode()); (old / "self-improve/log.md").write_bytes(b"- 2026-12-01 new skill dep: tried\n")
            out = si("v", e, r, "old-notes", "copy"); want(w + "old notes are copied, the originals stay", "an older fact" in text(c / "rules/older.md") and "an older fact" in text(old / "rules/older.md"), out)
            if KEY in text(c / "skills/dep/SKILL.md"): say("KNOWN 1, a key in an old skill is copied")
            share = h / "share"; share.mkdir(); e0 = env(h); si("v", e0, h, "sync", "on", str(share), "--private"); si("v", e0, h, "sync", "now"); told = lambda: "".join(text(p) for p in sorted(share.rglob("*.txt"))); a = told(); (c / "self-improve/settings.md").unlink(); si("v", e, h, "note", "tools", facts="after the variable"); si("v", e, h, "sync", "now"); si("v", e0, h, "sync", "now")
            want(w + "with sync on, setting the variable takes nothing out of the shared folder", "an older fact" in a and "an older fact" in told() and "an older fact" in text(old / "rules/older.md"), a, told())
def lock():      # saves side by side, one of them ended half-way: what says "Saved:" is in the file, and nothing that was there goes
    h = T / "lock"; settings(h / ".claude"); e = env(h); f = h / ".claude/rules/t.md"; kept = []; stay = refused = 0
    cmd = lambda fact: ([BASH, (ARMS["v"] / "hooks/si.sh").as_posix(), "note", "t"], fact) if not PS else ([EXE, "-NoProfile", "-NonInteractive", "-ExecutionPolicy", "Bypass", "-Command", f"@'\n{fact}\n'@ | & {q(ARMS['v'] / 'hooks/win/si.ps1')} note t"], "")
    for i in range(12):
        ps = []
        for j in range(4): c, inp = cmd(f"fact {i}-{j} end"); p = subprocess.Popen(c, stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, env=e, cwd=h); p.stdin.write((inp + "\n").encode()); p.stdin.close(); ps.append(p)
        time.sleep(R.uniform(.1, 2.5 if WIN else .5)); ps[3].terminate()
        for j, p in enumerate(ps):
            out = p.stdout.read().decode("utf-8", "replace"); p.wait(60)
            if "Saved: fact" in out: kept.append(f"fact {i}-{j} end")
            elif j < 3: refused += 1; print(f"round {i}: not saved:", out.strip()[:160], flush=True)
        lk = h / ".claude/self-improve/note.lock"
        if lk.exists(): stay += 1; lk.unlink()
        gone = [x for x in kept if f"- {x} (" not in text(f)]
        if gone: say("STOP a saved note is not in the file:", f"round {i}", gone); kept = [x for x in kept if x not in gone]
    COUNT.update(saved=len(kept), refused=refused, lock_left=stay)
{"guard": guard, "fuzz": fuzz, "notes": notes, "lock": lock}[PART]()
print("COUNT", PART, SH, sys.platform, json.dumps(COUNT, ensure_ascii=False))
sys.exit(any(k.startswith("STOP") for k in COUNT))
