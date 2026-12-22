#!/usr/bin/env python3
"""The plugin on Windows without Git Bash. On Windows only:
  python dev/test_windows.py both     Git Bash is there: the bash scripts and the PowerShell scripts side by side on the same input
  python dev/test_windows.py alone    Git Bash is gone (checked first): install, save, load, guard and undo with PowerShell alone
Each in Windows PowerShell 5.1 and in PowerShell 7. PowerShell is started the way Claude Code 2.1.354 starts it for hooks and for its PowerShell tool,
as seen on GitHub's Windows machine; Claude Code itself is not run here (dev/test_windows_app.py does that). All keys are fake."""
import collections, json, os, random, re, shutil, subprocess, sys, tempfile, time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
import test_secret_guard as tg
REPO = Path(__file__).resolve().parent.parent; PLUGIN = Path(os.environ.get("SI_PLUGIN") or REPO / "plugin"); TODAY = "2026-12-08"; HEAD = "<!-- managed by self-improve -->\n"
HOOKS = json.loads((PLUGIN / "hooks/hooks.json").read_text(encoding="utf-8"))["hooks"]
SHELLS = {"5.1": shutil.which("powershell"), "7": shutil.which("pwsh")}
V32 = tg.V32; done = []; COUNT = {}
def ok(name, good, detail=""):
    done.append(bool(good))
    if not good: print("FAIL", name, "|", str(detail)[:900], flush=True)
def env_for(home, plugin, **extra):
    e = {k: v for k, v in os.environ.items() if k.upper() not in ("HOME", "PSMODULEPATH") and not k.startswith("CLAUDE")}
    return {**e, "USERPROFILE": str(home), "CLAUDE_PLUGIN_ROOT": str(plugin), "SELF_IMPROVE_TODAY": TODAY, **extra}
def start(shell, command, stdin, env, cwd=None, policy="Bypass"):
    q = subprocess.run([SHELLS[shell], "-NoProfile", "-NonInteractive", "-ExecutionPolicy", policy, "-Command", command], input=stdin, capture_output=True, env=env, cwd=cwd, timeout=120)
    return q.returncode, q.stdout.decode("utf-8", "replace").replace("\r\n", "\n"), q.stderr.decode("utf-8", "replace")
def hook(shell, text, data, env, cwd=None, **k):      # as Claude Code runs a hook: it turns ${NAME} into ${env:NAME} and adds the last line
    text = re.sub(r"\$\{(CLAUDE_\w+)\}", r"${env:\1}", text) + "\n; if (-not $?) { if ($LASTEXITCODE -eq 2) { exit 2 } }"
    return start(shell, text, (data if isinstance(data, str) else json.dumps(data, ensure_ascii=False)).encode(), env, cwd, **k)
def tool(shell, command, env, cwd=None):      # as Claude Code's PowerShell tool runs a command
    e = {**env, "SI_TEST_SCRIPT": command}; e.pop("CLAUDE_PLUGIN_ROOT", None)      # that variable is not there in the tool
    return start(shell, "[Console]::OutputEncoding = New-Object Text.UTF8Encoding($false); Invoke-Expression -Command $env:SI_TEST_SCRIPT", b"", e, cwd)
q = lambda s: "'" + s.replace("'", "''") + "'"
def si(shell, plugin, env, cwd, *a, facts=None):
    c = "& " + q(str(plugin / "hooks/win/si.ps1")) + " " + " ".join(x if re.fullmatch(r"[\w-]+", x) else q(x) for x in a)
    if facts is not None: c = "@'\n" + facts + "\n'@ | " + c
    return tool(shell, c, env, cwd)
GUARD = HOOKS["PreToolUse"][0]["hooks"][0]["command"]
def guard(shell, data, env): rc, out, err = hook(shell, GUARD, data, env); return (2 if '"permissionDecision":"deny"' in out else 0), rc, out, err
def patient(*a): p = guard(*a); return guard(*a) if "too long to be checked" in p[2] else p      # six run side by side: a slow machine gets a second go
def cases():
    """The cases of dev/test_secret_guard.py: taken from its main() at its first call of the guard."""
    class Got(Exception): pass
    def grab(*a, **k): f = sys._getframe(1).f_locals; raise Got(f["cases"], f["raw_cases"])
    was, tg.run = tg.run, grab
    try: tg.main()
    except Got as g: c, r = g.args
    finally: tg.run = was
    return [(n, w, json.dumps(d, indent=k.get("indent")), s) for n, w, d, k, s in c] + [(n, w, raw, None) for n, w, raw in r]

# ---------- side by side ----------
def files(home, proj):
    out = {f.relative_to(home).as_posix(): f.read_bytes() for d in ("rules", "self-improve") for f in (home / ".claude" / d).rglob("*") if f.is_file() and not f.name.startswith("track.")}      # the track record is kept by bash only
    out["proj"] = (proj / "CLAUDE.local.md").read_bytes() if (proj / "CLAUDE.local.md").exists() else None
    return {k: v and v.replace(str(home).replace("\\", "/").encode(), b"~") for k, v in out.items() if "self-improve-state" not in k}
WORDS = "deploy the gateway on staging after tests pass with green build never friday always squash merge ask first vault cluster r\u00e9gion na\u00efve \u4f60\u597d $HOME `tick` a\\b \"quoted\" 100% *star* [x] it's {a} <b> #c & | ; ( )".split(" ")
def sequences(shell, seeds):
    n = collections.Counter()
    for seed in seeds:
        rnd = random.Random(seed); t = Path(tempfile.mkdtemp(prefix="sq \u00e9 ")).resolve(); homes = {}
        first = None
        if rnd.random() < .7:
            x = HEAD + "# Portkey: how we use it\n\nSome words of mine.\n- old one (2026-10, told by user)\n- old two (2026-10, told by user)\n\n## More\n- old three (2026-10, told by user)\n" + ("" if rnd.random() < .5 else "\nlast words")
            first = (b"\xef\xbb\xbf" if rnd.random() < .3 else b"") + (x.replace("\n", "\r\n") if rnd.random() < .4 else x).encode()
        for arm in ("bash", "ps", "mixed"):
            h = t / arm; p = h / "my proj"; (h / ".claude/rules").mkdir(parents=True); (h / ".claude/self-improve").mkdir(); p.mkdir(); subprocess.run(["git", "init", "-q", str(p)], check=True)
            (h / ".claude/self-improve/settings.md").write_bytes(b"mode: auto\ncap: 5\nloaded_notes: 0\n")      # moving long notes out of the session is not in the PowerShell script
            if first: (h / ".claude/rules/portkey.md").write_bytes(first)
            homes[arm] = (h, p)
        def run(arm, *a, facts=None):
            h, p = homes[arm]; e = env_for(h, PLUGIN)
            if arm == "ps" or (arm == "mixed" and (step + seed) % 2): out = si(shell, PLUGIN, e, p, *a, facts=facts)
            else:
                r = subprocess.run([tg.BASH, (PLUGIN / "hooks/si.sh").as_posix(), *a], input=(facts or "").encode(), capture_output=True, env={**e, "HOME": str(h)}, cwd=p); out = (r.returncode, r.stdout.decode(), r.stderr.decode())
            return out[1].replace(h.as_posix(), "~").rstrip("\n"), out[2]
        for step in range(rnd.randint(8, 16)):      # a fact may come again in capitals, but for its accented letters: there Git Bash and PowerShell differ
            topic = rnd.choice(["portkey", "Grafana", "working-style", "repo", "n8n flows"]); b = files(*homes["bash"]); key = "proj" if topic == "repo" else ".claude/rules/" + topic.lower().replace(" ", "-") + ".md"
            have = [l.strip("\r") for l in (b.get(key) or b"").decode().split("\n") if l.startswith("- ")]; part = lambda: rnd.choice(have)[2:].split(" (20")[0]
            new = lambda i=0: f"u{step}{'abc'[i]} " + " ".join(rnd.choice(WORDS) for _ in range(rnd.randint(3, 9))); k = rnd.random(); facts = None
            if step < 7: topic = "portkey"; key = ".claude/rules/portkey.md"; k = (.9, .75, .6, .28, .4, 0, .68)[step]; have = [l.strip("\r") for l in (b.get(key) or b"").decode().split("\n") if l.startswith("- ")]      # one of each kind in every sequence: a save, one with a check, replace, history, remove, undo, a secret
            if k < .25: a = ("undo",) if rnd.random() < .6 else ("undo", str(rnd.randint(1, step + 1)))
            elif k < .3: a = ("history", str(rnd.randint(1, 20)))
            elif have and k < .5: a = ("note", topic, "--remove", part())
            elif have and k < .65: a = ("note", topic, "--replace", part()); facts = new()
            elif k < .7: a = ("note", topic); facts = f"the {topic} password: {V32}"
            elif k < .78: a = ("note", topic, "--found", "grep -n \"x\" a.py", "--from", "a talk, today"); facts = new()
            else: a = ("note", topic); facts = "\n".join(["- " + new(j) + " " if j else new(j) for j in range(rnd.randint(1, 3))] + ([re.sub("[a-z]+", lambda m: m[0].upper(), part())] if have and rnd.random() < .3 else []))
            res = {arm: run(arm, *a, facts=facts) for arm in homes}; now = {arm: files(*homes[arm]) for arm in homes}; n["steps"] += 1; n[a[0] if a[0] != "note" else a[2][2:] if len(a) > 2 else "secret" if V32 in facts else "add"] += 1
            for arm in ("ps", "mixed"):
                same = res[arm][0].replace("\r", "") == res["bash"][0].replace("\r", "") and not res[arm][1]; same_files = now[arm] == now["bash"]
                if not (same and same_files):
                    n["different"] += 1; diff = {k: (now["bash"].get(k), now[arm].get(k)) for k in set(now["bash"]) | set(now[arm]) if now["bash"].get(k) != now[arm].get(k)}
                    ok(f"PowerShell {shell}, sequence {seed}, step {step}, {arm}: same answer and files as bash for {a}", False, (facts, res["bash"], res[arm], diff)); break
            else: continue
            break
        n["sequences"] += 1; shutil.rmtree(t, ignore_errors=True)
    return n
def texts(seed, n):
    """Lines about secrets and about names, made at run time: every way to put them that the rules know, and the lines of the guard's own tests, changed a little."""
    r = random.Random(seed); an = "abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789"; pick = lambda a, k: "".join(r.choice(a) for _ in range(k)); hexd = "0123456789abcdef"
    value = [lambda: pick(an, r.randint(16, 44)), lambda: pick(hexd, 32), lambda: pick(an + "-_", 30), lambda: pick(an, 8) + "!" + pick(an, 3), lambda: pick("ABCDEFGHIJKLMNOPQRSTUVWXYZ234567", 32), lambda: "-".join(pick(hexd, k) for k in (8, 4, 4, 4, 12)),
             lambda: "-".join(r.choice("gateway staging prod token key secret v2 build eu west1 node07 team42".split()) for _ in range(4)), lambda: pick(an.lower()[:26], 9), lambda: "kv/data/" + pick(an, 5) + "/prod", lambda: "staging-gateway-" + pick(hexd, r.randint(8, 24)), lambda: pick("0123456789", 7), lambda: r.choice(["${TOKEN}", "<your-token>", "PORTKEY_API_KEY", "changeme"])]
    name = "password|passwd|DB_PASSWORD|userPassword|passphrase|pass|user_pass|pwd|pw|secret|client_secret|token|access_token|api key|API_KEY|apikey|credentials|key|azureKey|authToken|nonce|seed|license key|private key|PAT|Key Vault|secret id|token id|key id|password manager|public key|sort key|tenant id".split("|")
    about = ["", " for the staging gateway", " (prod, shared)", " of the admin account", " that Dana gave us", " for metric ingest, prod tenant", " id for CI", " in use"]; sep = [": ", " = ", "=", " is ", " -> ", " - ", " \u2014 ", " equals ", " holds ", " is set to ", ":", " ", " => ", ":\t", ":\u00a0", " : ", ": \u200b", " is\u202f"]
    lead = ["", "- ", "The ", "our ", "Login for the wiki ", "Ticket for the ", "Workspace id for the ", "Request id returned when the old ", "User ID=app, ", "client_id=portal ", "user id is jdoe and the ", "login id: jdoe ", "Tenant id app, ", "Workspace id: used by the ", "if (id == other) ", "Portal (", "API key id (not the ", "export ", "n8n uses the ", "so for the node the ", "  "]; wrap = ["%s", '"%s"', "'%s'", "`%s`", "<%s>", "{%s}", '"<%s>"', "**%s**", "(%s)", "%s,", "%s.", "%s (2026-12, told by user)"]
    old = list(tg.FAKE.values()) + list(tg.SAFE.values()); out = []
    for _ in range(n):
        k = r.random()
        if k < .7: s = r.choice(lead) + r.choice(name) + r.choice(about) + r.choice(sep) + r.choice(wrap) % r.choice(value)()
        else:
            s = r.choice(old); p = r.randrange(len(s)); c = r.random()
            s = s[:p] + s[p + r.randint(1, 3):] if c < .3 else s[:p] + r.choice(" .:=-_\"'<>()\n" + an) + s[p:] if c < .6 else s.swapcase() if c < .7 else s[:p] + s[p:].upper() if c < .8 else s + "\n" + r.choice(old) if c < .9 else s.replace(" ", "  ")
        if r.random() < .15: s = r.choice(["plain words, ", "see https://x.example/a?b=c ", "caf\u00e9 "]) + s
        if r.random() < .15: s += "\n" + r.choice(lead) + r.choice(name) + r.choice(sep) + r.choice(value)()
        out.append(s)
    return out
def verdicts(what, lines, tmp, turns=False):
    """What each guard says about each text, many texts in one process. bash: the functions of the script, up to its self-test, in four processes side by side."""
    if what == "bash" and len(lines) > 99:
        k = len(lines) // 4 + 1; parts = [lines[i:i + k] for i in range(0, len(lines), k)]; dirs = [tmp / f"part{i}" for i in range(len(parts))]; [d.mkdir(exist_ok=True) for d in dirs]
        with ThreadPoolExecutor(4) as pool: return sum(pool.map(lambda a: verdicts("bash", *a), zip(parts, dirs)), [])
    f = tmp / "texts.txt"; f.write_bytes("\n".join(lines).encode() + b"\n"); o = tmp / f"{what}.out"
    if what == "bash":
        s = tmp / "b.sh"; src = tg.GUARD.read_bytes().split(b"\nself_test() {")[0]
        if turns: src = src.replace(b"//[0-9]/d}", b"//[0-9]/0}").replace(b"//ld/", b"//l0/").replace(b"//dl/", b"//0l/").replace(b"//Ud/", b"//U0/").replace(b"//dU/", b"//0U/").replace(b'[ "${#p}" -ge 16 ] && return 1; continue; fi', b'[ "${#p}" -ge 16 ] && return 1; fi')      # see both()
        s.write_bytes(src + b"""
while IFS= read -r line; do SECONDS=0; unescape "$line"; find_in_parts "$OUT"
  if [ -z "$KIND" ]; then case $line in *\\\\u003[cCeE]*) LT="<"; GT=">"; unescape "$line"; LT=""; GT=""; find_in_parts "$OUT" ;; esac; fi
  printf '%s\\n' "$KIND"; done < "$1" > "$2"
""")
        r = subprocess.run([tg.BASH, s.as_posix(), f.as_posix(), o.as_posix()], capture_output=True)
    else:
        s = tmp / "p.ps1"; s.write_text("param($a, $b)\n. '%s'\n[IO.File]::WriteAllLines($b, [string[]]@(foreach ($l in [IO.File]::ReadAllLines($a)) { $script:Since = [DateTime]::Now; Find-InEscaped $l }))\n" % (PLUGIN / "hooks/win/find-secret.ps1"))
        r = subprocess.run([SHELLS[what], "-NoProfile", "-ExecutionPolicy", "Bypass", "-File", str(s), str(f), str(o)], capture_output=True)
    if r.stderr: print(what, r.stderr.decode("utf-8", "replace")[:1500])
    return o.read_text(encoding="utf-8").split("\n")[:-1]
def both():
    every = cases(); empty = Path(tempfile.mkdtemp()); benv = {"HOME": str(empty)}
    with ThreadPoolExecutor(6) as pool:
        base = list(pool.map(lambda c: tg.run(None, raw=c[2], home=empty), every))
        for sh in SHELLS:
            for (name, want, raw, secret), b, p in zip(every, base, pool.map(lambda c: patient(sh, c[2], env_for(empty, PLUGIN)), every)):
                code, rc, out, err = p
                ok(f"PowerShell {sh}, {name}: wanted {want}, bash says {b[0]}, PowerShell {code}", code == want == b[0] and rc == 0 and not err and (secret is None or secret not in out), out + err)
                ok(f"PowerShell {sh}, {name}: the same words", out.strip() == b[1].strip(), (b[1], out))
    print(f"the cases of test_secret_guard.py: {len(every)} on each PowerShell, in the real hook command", flush=True)
    seed = int(os.environ.get("SEED", "1")); n = int(os.environ.get("N", "4000")); r = random.Random(seed)
    repo = [l for f in [*REPO.glob("*.md"), *REPO.glob("docs/*.md"), *REPO.glob("dev/*.py"), *REPO.glob("dev/*.md"), *REPO.glob("plugin/**/*.md"), *REPO.glob("plugin/hooks/*.sh"), *REPO.glob("evals/harness/**/*.py")] for l in f.read_text(encoding="utf-8").split("\n") if l.strip()]
    long = ["\n".join(r.choice(repo)[:300] for _ in range(r.randint(30, 200))) + ("\npassword: " + V32 if i % 2 else "") for i in range(40)]
    for what, lines in (("made-up lines", [*tg.FAKE.values(), *tg.SAFE.values(), *texts(seed, n)]), ("lines of this repo", r.sample(repo, min(n, len(repo)))), ("long texts", long)):
        lines = [json.dumps(l, ensure_ascii=r.random() < .5)[1:-1] for l in lines]
        with tempfile.TemporaryDirectory() as d:
            t = {}; got = {}
            for w in ("bash", *SHELLS): t0 = time.time(); got[w] = verdicts(w, lines, Path(d)); t[w] = round(time.time() - t0, 1)
            # Why PowerShell alone refuses a text: it has a blank that is not a plain one; or bash does not count the turns between letters and digits in name_by_parts, because its "d" for a digit is then taken for a small letter, or takes 12 to 15 hex digits for a hash without counting
            alone = [l for l, b, *p in zip(lines, *got.values()) if any(p) and not b]; put = lambda a: [re.sub("(\\\\u00a0|[\u0085\u00a0\u1680\u2000-\u200a\u2028\u2029\u202f\u205f\u3000])", " ", l) for l in a]
            left = [l for l, k in zip(alone, verdicts("bash", put(alone), Path(d))) if not k] if alone else []; why = verdicts("bash", put(left), Path(d), turns=True) if left else []
            print(f"{what}: {len(alone)} refused by PowerShell only: {len(alone) - len(left)} for a blank of another kind, {sum(map(bool, why))} for turns between letters and digits"); COUNT[f"{what}, by PowerShell only"] = {"a blank of another kind": len(alone) - len(left), "turns between letters and digits": sum(map(bool, why)), "no known reason": len(left) - sum(map(bool, why))}; ok(f"{what}: a known reason for each", all(why), [l for l, k in zip(left, why) if not k][:5])
        for sh in SHELLS:
            b, p = got["bash"], got[sh]; ok(f"{what}: an answer for each", len(b) == len(p) == len(lines), (len(b), len(p), len(lines)))
            weaker = [(l, x) for l, x, y in zip(lines, b, p) if x and not y]; stricter = [(l, y) for l, x, y in zip(lines, b, p) if y and not x]; other = [(x, y) for x, y in zip(b, p) if x and y and x != y]
            COUNT[f"{what}, PowerShell {sh}"] = {"texts": len(lines), "refused by bash": sum(map(bool, b)), "of them not by PowerShell": len(weaker), "by PowerShell only": len(stricter)}
            print(f"{what}, PowerShell {sh}: {len(lines)} texts, {sum(map(bool, b))} refused by bash, {len(weaker)} of them not by PowerShell; {len(stricter)} refused by PowerShell only; {len(other)} with another word for the kind; seconds {t}", flush=True)
            for x, y in list(dict.fromkeys(other))[:6]: print("  another word:", x, "|", y)
            ok(f"{what}, PowerShell {sh}: nothing that bash refuses gets through", not weaker, [(re.sub(r"[A-Za-z0-9]{24,}", lambda m: m[0][:20] + "...", l)[:260], k) for l, k in weaker[:6]])
    for sh in SHELLS:
        with ThreadPoolExecutor(4) as pool: c = sum(pool.map(lambda s: sequences(sh, [s]), range(seed * 100, seed * 100 + int(os.environ.get("SEQ", "12")))), collections.Counter())
        print(f"notes, PowerShell {sh}: {dict(c)}: the same answers and the same bytes in every file as bash, also when the two take turns" if not c["different"] else f"notes, PowerShell {sh}: {dict(c)}", flush=True); COUNT[f"notes, PowerShell {sh}"] = {k: c[k] for k in ("steps", "add", "replace", "remove", "found", "secret", "undo", "history", "different")}; ok("sequences ran", c["steps"] > 50, c)

# ---------- without Git Bash ----------
def alone():
    left = [n for n in ("bash", "sh", "git-bash", "dash", "zsh") if shutil.which(n)] + [d for d in (r"C:\Program Files\Git", r"C:\Program Files (x86)\Git", r"C:\msys64", r"C:\cygwin64") if os.path.exists(d)]
    ok("no bash can be found on this machine", not left, left)
    for sh in SHELLS:
        t = Path(tempfile.mkdtemp(prefix="wi ")).resolve(); home = t / "Zo\u00eb \u00dcn\u00ef's home"; proj = t / "my pr\u00f6j"; proj.mkdir(); home.mkdir()
        plug = home / ".claude/plugins/cache/x y/self-improve \u00e9/0.2.x"; shutil.copytree(PLUGIN, plug); env = env_for(home, plug); C = home / ".claude"
        P = f"PowerShell {sh}: "; say = lambda ev, i=0, j=0, **f: hook(sh, HOOKS[ev][i]["hooks"][j]["command"], {"session_id": "s-1", "cwd": str(proj), "hook_event_name": ev, **f}, env, proj)
        read = lambda rel: (C / rel).read_bytes() if (C / rel).exists() else None
        note = lambda *a, facts=None, cwd=proj: si(sh, plug, env, cwd, *a, facts=facts)
        # session start
        rc, out, err = say("SessionStart"); ok(P + "the rules arrive, word for word", rc == 0 and not err and out.strip() == (PLUGIN / "context/standing-rules.md").read_text(encoding="utf-8").strip(), (rc, out[:300], err))
        rc, out, err = say("SessionStart", 0, 1, source="startup")
        W = dict(re.findall(r"^(W1|W2|W3|WELCOME_ANSWER|FALLBACK_HEAD|FALLBACK_TAIL|SILENCE)='([^'\n]*)'$", (PLUGIN / "hooks/si.sh").read_text(encoding="utf-8"), re.M))
        ok(P + "the first session gets the welcome and the settings file", rc == 0 and not err and all(W[k] in out for k in ("W1", "W2", "W3", "WELCOME_ANSWER")) and read("self-improve/settings.md") == b"mode: ask\ncap: 30\npage_refresh: on\nsecret_guard: on\n", (rc, out, err))
        ok(P + "a session is told what does not work here and how to run the commands", "has no Git Bash" in out and "needs Git for Windows" in out and str(plug / "hooks/win/si.ps1").replace("\\", "/") in out, out)
        rc, out, err = say("SessionStart", 0, 1, source="startup"); ok(P + "the second session gets no welcome", rc == 0 and "has no Git Bash" in out and W["W1"] not in out, out)
        rc, out, err = say("UserPromptSubmit", prompt="caf\u00e9"); ok(P + "a prompt gets the fixed reminder", (rc, out.strip(), err) == (0, W["FALLBACK_HEAD"] + W["FALLBACK_TAIL"] + W["SILENCE"], ""), (rc, out, err))
        rc, out, err = tool(sh, "& " + q(str(plug / "skills/notes-page/scripts/notes-page.ps1")) + " -Quiet", env, proj); page = (read("self-improve/notes.html") or b"").decode(); ok(P + "the notes page is built, without a key, so it copies requests as before", rc == 0 and not err and "<html" in page and '"key":' not in page, (rc, out, err, len(page)))
        was = {f.name: f.read_bytes() for f in (C / "self-improve").glob("*") if f.is_file()}; rc, out, err = say("UserPromptSubmit", prompt="Save these edits from my notes page (" + "k" * 24 + "):\n#a1 remove ~/.claude/rules/portkey.md\nold - x (2026-12, told by user)\nEnd of the edits."); ok(P + "edits copied from a page that Git Bash built get the fixed reminder and change nothing", (rc, out.strip(), err) == (0, W["FALLBACK_HEAD"] + W["FALLBACK_TAIL"] + W["SILENCE"], "") and was == {f.name: f.read_bytes() for f in (C / "self-improve").glob("*") if f.is_file()}, (rc, out, err))
        for ev in ("Stop", "SubagentStart", "PostToolUseFailure", "PreCompact"): ok(P + f"the {ev} hook is quiet", say(ev) == (0, "", ""), say(ev))
        # saving
        rc, out, err = note("note", "portkey", facts="all calls go through the gateway"); ok(P + "ask mode proposes and writes nothing", out.startswith("Proposed: all calls go through the gateway (2026-12, told by user) -> ~/.claude/rules/portkey.md") and not (C / "rules/portkey.md").exists(), out + err)
        rc, out, err = note("note", "portkey", "--ok", facts="all calls go through the gateway"); ok(P + "and saves after the yes", out.strip() == "Saved: all calls go through the gateway -> ~/.claude/rules/portkey.md" and read("rules/portkey.md") == (HEAD + "# Portkey: how we use it\n- all calls go through the gateway (2026-12, told by user)\n").encode(), out + err)
        (C / "self-improve/settings.md").write_bytes(b"\xef\xbb\xbfmode: auto\r\ncap: 30\r\n")
        rc, out, err = note("note", "Portkey", "--session", "s-1", facts="  Z\u00fcrich \u2192 na\u00efve \u4f60\u597d, it's \"quoted\" $HOME `tick` 100%\r\n\r\nsecond fact"); one = read("rules/portkey.md")
        ok(P + "accents, arrows and signs are saved as they were told, settings with a byte-order mark and Windows line ends are read", "Saved: Z\u00fcrich \u2192 na\u00efve \u4f60\u597d, it's \"quoted\" $HOME `tick` 100% -> " in out and "Saved: second fact" in out and "- Z\u00fcrich \u2192 na\u00efve \u4f60\u597d, it's \"quoted\" $HOME `tick` 100% (2026-12, told by user)\n- second fact (".encode() in one and "added \"second fact\"" in read("self-improve/log.md").decode(), out + err + str(one))
        rc, out, err = note("note", "portkey", "--replace", "SECOND", facts="third fact"); ok(P + "replace", "(replaced: second fact)" in out and b"second" not in read("rules/portkey.md") and b"third fact" in read("rules/portkey.md"), out + err)
        rc, out, err = note("undo"); ok(P + "undo takes it back byte for byte", out.startswith("Undone:") and read("rules/portkey.md") == one, out + err)
        rc, out, err = note("undo"); rc, out2, err = note("history"); ok(P + "undo again takes back both lines of the save before", out.count("Undone: no longer saved") == 2 and read("rules/portkey.md").count(b"\n- ") == 1 and "[undone]" in out2 and "[undoes 2]" in out2, out + out2 + err)
        rc, out, err = note("note", "portkey", "--remove", "gateway"); gone = read("rules/portkey.md") is None; rc, out2, err = note("undo"); ok(P + "removing the last note takes the file away, undo brings it back", gone and "is gone)" in out and read("rules/portkey.md") == (HEAD + "# Portkey: how we use it\n- all calls go through the gateway (2026-12, told by user)\n").encode(), out + out2 + err)
        rc, out, err = note("note", "ctl", "--found", "grep x\r\n@9 2026-12-08 add 0 0 C:/x/other.md\n+gone", facts="a fact\r@9 2026-12-08 add 0 0 C:/x/other.md\r+gone with\ta tab"); h = read("self-improve/history.md").decode(); ok(P + "a line end inside a fact or a check cannot write a change of its own", "Saved: a fact @9 " in out and b"\r" not in read("rules/ctl.md") and read("rules/ctl.md").count(b"\n") == 3 and "\n@9" not in h and "\r" not in h, (out, err, h[-600:]))
        # files of another form
        x = b"\xef\xbb\xbf" + (HEAD + "# Win\nmy words \u00e9\n- old (2026-10, told by user)").replace("\n", "\r\n").encode(); (C / "rules/win.md").write_bytes(x)
        rc, out, err = note("note", "win", facts="new"); mid = read("rules/win.md"); rc, out2, err = note("undo"); ok(P + "a file with a byte-order mark, Windows line ends and no last line end keeps all three", mid == x + "\r\n- new (2026-12, told by user)".encode() and read("rules/win.md") == x, (out, out2, err, mid))
        for kind, raw in (("UTF-16", (HEAD + "- old (2026-10, told by user)\n").encode("utf-16")), ("the old code page", (HEAD + "- Z\u00fcrich (2026-10, told by user)\n").encode("cp1252"))):
            (C / "rules/odd.md").write_bytes(raw); rc, out, err = note("note", "odd", "--remove", "old"); rc2, out2, err2 = note("note", "odd", facts="new"); left = {f.name: f.read_bytes() for f in (C / "rules").glob("odd*")}
            ok(P + f"a file in {kind} is left as it is", left.pop("odd.md") == raw and all(b"- new" in v for v in left.values()), (out, out2, err2, left)); [f.unlink() for f in (C / "rules").glob("odd*")]
        (C / "rules/mine.md").write_bytes(b"# mine\n"); rc, out, err = note("note", "mine", facts="new"); ok(P + "the user's own file is not touched", read("rules/mine.md") == b"# mine\n" and b"- new" in (read("rules/mine-notes.md") or b""), out + err)
        # a secret, pausing, a repo that is switched off, the repo's own file
        log = read("self-improve/log.md"); rc, out, err = note("note", "portkey", facts="the portkey password: " + V32); ok(P + "a secret is not saved, and not repeated", out.startswith("Not saved: the text looks like it contains") and V32 not in out and read("self-improve/log.md") == log, out + err)
        rc, out, err = note("pause", "s-1"); rc, a1, err = note("note", "portkey", "--session", "s-1", facts="paused fact"); rc, a2, err = say("UserPromptSubmit", prompt="x"); rc, a3, err = note("note", "portkey", "--session", "s-1", "--asked", facts="asked fact"); rc, a4, err = note("resume", "s-1"); rc, a5, err = note("note", "portkey", "--session", "s-1", facts="later fact")
        ok(P + "pause, --asked and resume", out.startswith("Saving paused") and a1.startswith("Not saved: saving is paused") and "saving is paused for this session" in a2 and "Saved: asked fact" in a3 and "Saving is otherwise paused." in a3 and a4.strip() == "Saving resumed." and "Saved: later fact" in a5 and b"paused fact" not in read("rules/portkey.md"), (out, a1, a2, a3, a4, a5, err))
        swap = str(proj)[0].swapcase() + str(proj)[1:].replace("\\", "/").upper()
        (C / "self-improve/settings.md").write_bytes(("mode: auto\nno_save: " + swap + "\n").encode()); rc, out, err = note("note", "portkey", facts="off fact"); rc, out2, err = say("UserPromptSubmit", prompt="x"); ok(P + "a repo switched off counts whatever the drive letter, the slashes and the capitals", out.startswith("Not saved: saving is switched off for this repo") and "saving is switched off for this repo" in out2, out + out2 + err)
        import _winapi; far = t / "real place"; (far / "team/repo").mkdir(parents=True); _winapi.CreateJunction(str(far / "team"), str(t / "by link")); _winapi.CreateJunction(str(t / "by link"), str(t / "twice")); (t / "round").mkdir(); _winapi.CreateJunction(str(t / "round"), str(t / "loop")); (t / "round").rmdir(); _winapi.CreateJunction(str(t / "loop"), str(t / "round"))
        for how, off_, at in (("a link in the folder", far / "team/repo", t / "by link/repo"), ("a link in the setting", t / "by link/repo", far / "team/repo"), ("a link to a link", far / "team", t / "twice/repo")):
            (C / "self-improve/settings.md").write_bytes(f"mode: auto\nno_save: {off_}\n".encode()); rc, out, err = note("note", "portkey", "--dir", str(at), facts="off fact"); ok(P + f"a repo switched off, reached through {how}", out.startswith("Not saved: saving is switched off for this repo"), out + err)
        rc, out, err = note("note", "portkey", "--dir", str(t / "loop"), facts="loop fact"); ok(P + "two links to each other come to an end, and are not off", "Saved: loop fact" in out, out + err); note("undo")
        (C / "self-improve/settings.md").write_bytes(b"mode: auto\n")
        low = str(proj)[0].lower() + str(proj)[1:]; rc, out, err = note("note", "repo", "--dir", low, facts="here we squash"); rc, out2, err = note("undo"); rc, out3, err = note("undo", re.findall(r"^\d+", note("history")[1])[0]); ok(P + "a note for this folder goes into its CLAUDE.local.md, and undo finds it", "-> CLAUDE.local.md" in out and out2.startswith("Undone: no longer saved") and out3.startswith("Undone: saved again") and b"- here we squash (" in (proj / "CLAUDE.local.md").read_bytes(), (out, out2, out3, err))
        rc, out, err = note("checked", facts="- x"); ok(P + "checked says what is left to do by hand", rc == 0 and out.startswith("Checks are not counted here"), out + err)
        (C / "self-improve/settings.md").write_bytes(b"mode: ask\n"); (C / "rules/asked.md").write_bytes((HEAD + "- the port is 1 (2026-10, told by user)\n").encode())
        rc, out, err = note("note", "asked", "--replace", "port is 1", "--ok", "--answer", "yes, change it", facts="the port is 2"); there = b"the port is 2" in read("rules/asked.md"); rc, out2, err2 = note("undo", "--answer", "undo that"); ok(P + "--answer is taken by note and undo, though not compared here", there and b"the port is 1" in read("rules/asked.md"), out + err + out2 + err2)
        (C / "self-improve/settings.md").write_bytes(b"mode: auto\n")
        rc, out, err = note("note", "vpn", "--alone", "wireguard openvpn", "--with", "hotel laptop", facts="the vpn needs a badge"); ok(P + "--alone and --with are taken by note, though nothing is done with them here", rc == 0 and out.startswith("Saved: the vpn needs a badge") and b"wireguard" not in read("rules/vpn.md") and not (C / "self-improve/related.txt").exists(), out + err); note("undo")
        rc, out, err = note("try-skill", "ship", "--session", "s-1"); ok(P + "try-skill says that a draft is kept untried", rc == 0 and out.startswith("The steps cannot be tried here"), out + err)
        r2 = t / "a repo"; (r2 / ".git").mkdir(parents=True); rc, out, err = note("note", "repo", facts="here", cwd=r2); ok(P + "in a git repo without git to ask, the repo's file is not written", bool(shutil.which("git")) or (out.startswith("Not saved: this folder is a git repository") and not (r2 / "CLAUDE.local.md").exists()), out + err)
        with ThreadPoolExecutor(5) as pool: outs = list(pool.map(lambda i: note("note", "race", facts=f"fact number {i}")[1], range(5)))
        ok(P + "five sessions that save at once lose nothing", (read("rules/race.md") or b"").count(b"- fact number") == 5, outs)
        # the check for secrets broken: nothing is saved unchecked, and the rest goes on
        sentence = re.search(r'echo "(Not saved: the check for secrets did not answer[^"]*)"', (PLUGIN / "hooks/lib/note.sh").read_text(encoding="utf-8"))[1]; whole = (PLUGIN / "hooks/win/find-secret.ps1").read_text(encoding="utf-8")
        ways = {"gone": None, "empty": "", "cut off in the middle": whole[:len(whole) // 2], "dying": "'hm'; throw 'x'\n", "with a rule that fails": whole + "\nfunction Find-Secret { throw 'x' }\n", "that always says no": whole + "\nfunction Find-InEscaped { return '' }\n"}
        def broken(way):
            h = t / "broken" / re.sub(r"\W", "-", way); p2 = h / "plugin"; shutil.copytree(PLUGIN, p2); g = p2 / "hooks/win/find-secret.ps1"; c = h / ".claude"; (c / "rules").mkdir(parents=True); (c / "self-improve").mkdir(); (c / "self-improve/settings.md").write_bytes(b"mode: auto\n"); e = env_for(h, p2)
            if ways[way] is None: g.unlink()
            else: g.write_bytes(ways[way].encode())
            f = c / "rules/portkey.md"; f.write_bytes((HEAD + "- one (2026-10, told by user)\n").encode()); run = lambda *a, facts=None: si(sh, p2, e, h, "note", "portkey", *a, facts=facts); left = lambda: "".join(x.read_text(encoding="utf-8") for x in c.rglob("*") if x.is_file())
            tries = [run(facts="the portkey password: " + V32), run(facts="a plain fact"), run("--replace", "one", facts="two"), run("--found", "grep x", facts="three")]; held = left(); start = hook(sh, HOOKS["SessionStart"][0]["hooks"][0]["command"], {"session_id": "s", "cwd": str(h)}, e, h)
            gone = run("--remove", "one"); (c / "self-improve/settings.md").write_bytes(b"mode: auto\n- secret_guard: off\n"); off = run(facts="four")
            return tries, held, start, gone, off
        with ThreadPoolExecutor(3) as pool: seen = dict(zip(ways, pool.map(broken, ways)))
        for way, (tries, held, start, gone, off) in seen.items():
            ok(P + f"the check {way}: nothing is saved, in the words of the bash script", all(x[1].strip() == sentence and not x[2] for x in tries) and held.count("- one (") == 1 and not any(x in held for x in (V32, "plain fact", "two", "three")), (tries, held))
            ok(P + f"the check {way}: the rules still arrive, and a line can still be removed", "# Self-improvement rules" in start[1] and gone[1].startswith("Removed: (not repeated: the secret guard could not check the line)") and not gone[2], (start[1][:200], start[2], gone))
            ok(P + f"the check {way}, and the user had switched it off: saved", off[1].startswith("Saved: four") and not off[2], off)
        COUNT[P + "the check broken"] = {"ways": len(ways), "saves tried": sum(len(x[0]) for x in seen.values()), "refused": sum(y[1].strip() == sentence for x in seen.values() for y in x[0]), "saved": sum("Saved:" in y[1] for x in seen.values() for y in x[0]), "saved with the guard switched off": sum(x[4][1].startswith("Saved: four") for x in seen.values())}
        # the guard
        every = cases()
        with ThreadPoolExecutor(6) as pool:
            for (name, want, raw, secret), (code, rc, out, err) in zip(every, pool.map(lambda c: patient(sh, c[2], env), every)): ok(P + f"guard, {name}: wanted {want}, got {code}", code == want and rc == 0 and not err and (secret is None or secret not in out), out + err)
        W_ = lambda path, content: tg.payload("Write", file_path=path, content=content); key = "- key " + tg.FAKE["github token"]
        for name, want, data in (("a path in other capitals", 2, W_(r"c:\USERS\x\.Claude\Rules\a.md", key)), ("a path with blanks and accents", 2, W_(str(C / "rules/my n\u00f6te.md"), key)), ("a path of the PowerShell tool in other capitals", 2, tg.payload("PowerShell", command=f"'{key}' | Out-File $HOME\\.CLAUDE\\RULES\\a.md")), ("a no-break blank before the value", 2, W_(tg.WIN, "password:\u00a0" + V32)), ("the same folder names elsewhere", 0, W_(r"C:\work\claude\rules\a.md", key))):
            code, rc, out, err = guard(sh, json.dumps(data, ensure_ascii=False), env); ok(P + f"guard, {name}: wanted {want}, got {code}", code == want and rc == 0 and not err, out + err)
        slow = {}
        for name, want, content in (("250 KB with a key at the end", 2, json.dumps({f"k{i}": f'value "quoted" {i}' for i in range(6000)}) + "\n" + tg.FAKE["github token"]), ("200 KB of plain notes", 0, "- fact line number one (2026-12, told by user)\n" * 4200), ("200 KB of short lines with a password at the end", 2, "- fact line\n" * 17000 + "password: " + V32), ("200 KB of opening brackets", 0, "a { b1 " * 28000), ("100 KB in one line, the password in the middle", 2, "fact word " * 5000 + "password: " + V32 + " " + "fact word " * 5000), ("120 KB about tokens", 0, "- the token for the build is read from the vault at start-up (2026-12, told by user)\n" * 1400)):
            t0 = time.time(); code, rc, out, err = guard(sh, W_(tg.RULES, content), env); slow[name] = round(time.time() - t0, 1); ok(P + f"guard, {name}: wanted {want}, got {code} in {slow[name]} s", code == want and rc == 0 and slow[name] < 9, out[:300] + err)
        t0 = time.time(); code, rc, out, err = guard(sh, W_(tg.RULES, "password: <a1b2> " * 60000), env); slow["a text too long to check"] = round(time.time() - t0, 1); ok(P + "guard, a text that takes too long is refused in time", code == 2 and "too long to be checked" in out and time.time() - t0 < 10, (out[:200], err, slow))
        (C / "self-improve/settings.md").write_bytes(b"- secret_guard: off\r\n"); code, rc, out, err = guard(sh, W_(tg.RULES, key), env); ok(P + "guard, the user's off switch", code == 0 and rc == 0 and not out, out + err); 
        (C / "self-improve/settings.md").write_bytes("secret_guard:\u00a0off\n".encode()); code, rc, out, err = guard(sh, W_(tg.RULES, key), env); ok(P + "guard, an off switch that bash would not take", code == 2, out + err)
        with open(C / "self-improve/settings.md", "wb") as held:
            import msvcrt; held.write(b"secret_guard: off\n" * 9); held.flush(); held.seek(0); msvcrt.locking(held.fileno(), msvcrt.LK_NBLCK, 99); code, rc, out, err = guard(sh, W_(tg.RULES, key), env); ok(P + "guard, settings that cannot be read leave it on", code == 2 and rc == 0, out + err); held.seek(0); msvcrt.locking(held.fileno(), msvcrt.LK_UNLCK, 99)
        (C / "self-improve/settings.md").write_bytes(b"mode: auto\n")
        rc, out, err = tool(sh, "& " + q(str(plug / "hooks/win/secret-guard.ps1")) + " --self-test", env); ok(P + "guard, its self-test", re.fullmatch(r"secret guard self-test: ok \(1\d cases\)", out.strip()), out + err)
        ts = sorted((lambda t0: (guard(sh, W_(tg.RULES, "- a plain fact"), env), time.time() - t0)[1])(time.time()) for _ in range(5)); tp = sorted((lambda t0: (say("UserPromptSubmit", prompt="x"), time.time() - t0)[1])(time.time()) for _ in range(5))
        COUNT[P + "ms"] = {"guard": round(ts[2] * 1000), "prompt": round(tp[2] * 1000), "longest text": max(slow.values())}
        print(P + f"guard {ts[2] * 1000:.0f} ms, prompt {tp[2] * 1000:.0f} ms (median of 5, with the start of PowerShell); long texts, seconds: {slow}", flush=True)
        # a computer that lets no script run
        rc, out, err = hook(sh, HOOKS["SessionStart"][0]["hooks"][0]["command"], {"session_id": "s", "cwd": str(proj)}, env, proj, policy="Restricted"); ok(P + "where scripts are blocked the rules still arrive, with a word about it", "# Self-improvement rules" in out and "does not let the scripts of the plugin run" in out, out[-400:] + err)
        shutil.rmtree(t, ignore_errors=True)
        rc, out, err = tool(sh, "Set-StrictMode -Version Latest; . " + q(str(PLUGIN / "hooks/win/find-secret.ps1")) + "; 'all there'", env_for(Path.home(), PLUGIN)); ok(P + "no pattern is built from a name that does not exist", out.strip() == "all there" and not err, out + err)
    src = "".join(f.read_text(encoding="utf-8") for f in (PLUGIN / "hooks").rglob("*") if f.is_file()); ok("nothing changes the execution policy", "Set-ExecutionPolicy" not in src)
    ok("the PowerShell scripts are plain ASCII", all(f.read_bytes().isascii() for f in (PLUGIN / "hooks/win").glob("*.ps1")))

if __name__ == "__main__":
    if os.name != "nt" or sys.argv[1:] not in (["both"], ["alone"]): sys.exit(__doc__)
    print({k: v and subprocess.run([v, "-NoProfile", "-Command", "$PSVersionTable.PSVersion.ToString()"], capture_output=True, text=True).stdout.strip() for k, v in SHELLS.items()}, flush=True)
    {"both": both, "alone": alone}[sys.argv[1]]()
    print(f"{sum(done)}/{len(done)} passed"); sys.exit(not all(done))
