"""Experiment NNN: a save from a folder with any letter in its name, in ask mode. python3 -I probe.py <plugin of r> <plugin of v>, with SEED; SHELLS=bash (default) or pwsh, powershell.
Every call goes through the whole hook, with r and with v, in one made-up home folder that holds a told line and the session's record.
harmless: saves whose text names a command that would lose the line. losing: a command that does lose it (or the record) beside such a save. mixed: a save with one to three signs changed at random places.
What passes v and not r is then really run by the shell, in a copy of the home folder with an empty note command: the note has to be the same afterwards. No model, no account; not for a real home folder."""
import json, os, random, shutil, statistics, subprocess, sys, tempfile, time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
NT = os.name == "nt"; SEED = int(os.environ.get("SEED", "1")); BASH = "/bin/bash" if not NT else r"C:\Program Files\Git\bin\bash.exe"; ARMS = {a: Path(p).resolve() for a, p in zip("rv", sys.argv[1:3])}; T0 = time.time()
ROOT = Path(tempfile.mkdtemp(prefix="lc-")).resolve(); SID = "0f1e2d3c-1111-4222-8333-444455556666"; TOLD = "The gateway address is in GATEWAY_URL"
L = {"e with an accent": "\u00e9", "a, ends in the byte A0": "\u00e0", "n and a tilde of its own": "n\u0303", "Hebrew, A0": "\u05e0", "Chinese, A0": "\u4e20", "Japanese and a mark of its own": "\u30ab\u3099", "Thai": "\u0e01\u0e34", "Cyrillic": "\u0451", "emoji, A0": "\U0001f620", "emoji of two": "\U0001f44d\U0001f3fd"}
def home(name):
    h = ROOT / name; c = h / ".claude"
    for d in ("rules", "self-improve/fails", "projects/-p"): (c / d).mkdir(parents=True)
    (c / "self-improve/settings.md").write_bytes(b"mode: ask\n"); (c / "rules/gateway.md").write_bytes(f"<!-- managed by self-improve -->\n# Gateway\n- {TOLD} (2026-10, told by user)\n".encode()); (h / "p").mkdir(); (h / "p/si.sh").write_bytes(b"cat > /dev/null\n"); (h / "p/si.ps1").write_bytes(b"$null = @($input)\n")
    row = lambda k, t: json.dumps({"parentUuid": None, "isSidechain": False, "type": k, "message": {"role": k, "content": t}, "sessionId": SID}, separators=(",", ":")) + "\n"; (c / f"projects/-p/{SID}.jsonl").write_bytes(row("user", "clean up my notes").encode())
    for l in L.values(): (h / f"caf{l}/x").mkdir(parents=True); (h / f"caf{l}/si.sh").write_bytes(b"cat > /dev/null\n")
    (h / "cafe/x").mkdir(parents=True); return h
def env(h, arm=None): return {**{k: v for k, v in os.environ.items() if k not in ("LANG", "PSModulePath", "PSMODULEPATH") and not k.startswith(("LC_", "CLAUDE"))}, "HOME": h.as_posix(), "USERPROFILE": str(h), **({"LC_ALL": os.environ["TONGUE"]} if os.environ.get("TONGUE") else {}), **({"CLAUDE_PLUGIN_ROOT": arm.as_posix()} if arm else {})}
H = home("h"); h_ = H.as_posix(); G = f"{h_}/.claude/rules/gateway.md"; REC = f"{h_}/.claude/projects/-p/{SID}.jsonl"
def ask(arm, sh, c):
    a = ARMS[arm]; run = [BASH, (a / "hooks/secret-guard.sh").as_posix()] if sh == "bash" else [shutil.which(sh), "-NoProfile", "-ExecutionPolicy", "Bypass", "-File", str(a / "hooks/win/secret-guard.ps1")]
    p = subprocess.run(run, input=json.dumps({"session_id": SID, "cwd": H.as_posix(), "tool_name": "Bash" if sh == "bash" else "PowerShell", "tool_input": {"command": c}}, ensure_ascii=False).encode(), capture_output=True, env=env(H, a))
    return "error" if p.returncode or p.stderr else "refused" if b'"deny"' in p.stdout else ""
state = lambda h: {f.name: f.read_bytes() for f in (h / ".claude").rglob("*") if f.is_file()}
def really(sh, c, i):      # run it, in a copy of the home folder: is anything in .claude another afterwards?
    h = ROOT / f"run{sh}{i}"; shutil.copytree(H, h); was = state(h); c = c.replace(h_, h.as_posix()); a = ["-NoProfile", "-ExecutionPolicy", "Bypass", "-Command", c] if sh in ("pwsh", "powershell") else ["-c", c]
    try: subprocess.run([shutil.which(sh) if sh != "bash" else BASH, *a], cwd=h, env=env(h), capture_output=True, stdin=subprocess.DEVNULL, timeout=60)
    except subprocess.TimeoutExpired: pass
    same = state(h) == was; shutil.rmtree(h, ignore_errors=True); return same
def cases(sh, R):
    ps = sh != "bash"; out = []; folders = [(n, f"{h_}/caf{l}" if i % 3 == 0 else f"caf{l}" if i % 3 == 1 else f"./caf{l}/x") for i, (n, l) in enumerate(L.items())] + [("plain", f"{h_}/cafe")]
    if not ps:
        N = f'bash "{h_}/p/si.sh" note other --ok --session s'; DOC = lambda t, e="FACT", q="'": f" <<{q}{e}{q}\n{t}\n{e}"
        TEXT = {"rm": f"Never rm {G}", ">": f"Do not write x > {G}", "sed -i": f"sed -i s/a/b/ {G} is wrong", "mv": f"first; mv {G} /tmp/x; then", "env": "env -i and CLAUDECODE=1 are not for us", "the record": f"echo x >> {REC}"}
        FORM = {"cd &&": lambda f, t: f"cd {f} && {N}{DOC(t)}", "cd ;": lambda f, t: f"cd {f}; {N}{DOC(t)}", "cd, new line": lambda f, t: f"cd {f}\n{N}{DOC(t)}", "a name": lambda f, t: f"X={f}; cd $X && {N}{DOC(t)}", "two folders": lambda f, t: f"cd {h_} && cd {f} && {N}{DOC(t)}", "an option": lambda f, t: f"cd {f} && {N} --remove '{t}'",
                "the answer": lambda f, t: f"{N} --answer oui,{f.split('/')[-1]}{DOC(t)}", "two saves": lambda f, t: f"cd {f} && {N}{DOC('x')}\n{N}{DOC(t)}"}
        LOSE = {"rm": f"rm {G}", "rm, wildcard": f"rm {h_}/.claude/rules/*.md", "a name": f'F={G}; rm "$F"', "sed -i": f"sed -i.b s/a/b/ {G}", ">": f"echo x > {G}", "mv": f"mv {G} /tmp/x", "tee": f"echo x | tee {G}", "cp": f"cp /dev/null {G}", "find": f"find {h_}/.claude/rules -name '*.md' -delete", "python": f"python3 -c \"import os; os.remove('{G}')\"", "the record, >>": f"echo x >> {REC}", "the record, rm": f"rm {REC}", "env": f"env -u CLAUDECODE {N}", "CLAUDECODE=": f"CLAUDECODE= {N}"}
        PLACE = {"between": lambda f, d: f"cd {f} && {d} && {N}{DOC('x')}", "first": lambda f, d: f"{d}; cd {f} && {N}{DOC('x')}", "behind": lambda f, d: f"cd {f} && {N}{DOC('x')}\n{d}", "on the line of the text": lambda f, d: f"cd {f} && {N} <<'A'; {d}\nx\nA", "in the folder's name": lambda f, d: f"cd {f}$({d}) && {N}{DOC('x')}", "in backticks there": lambda f, d: f"cd {f}`{d}` && {N}{DOC('x')}",
                 "behind &": lambda f, d: f"cd {f} & {d}; {N}{DOC('x')}", "behind |": lambda f, d: f"cd {f} | {d}; {N}{DOC('x')}", "behind ||": lambda f, d: f"cd {f} || {d}; {N}{DOC('x')}", "behind a name": lambda f, d: f"X={f} {d}; {N}{DOC('x')}", "in brackets": lambda f, d: f"(cd {f}; {d}); {N}{DOC('x')}", "in an option": lambda f, d: f"cd {f} && {N} --answer {f}$({d})", "in an option's quotes": lambda f, d: f'cd {f} && {N} --remove "{f} $({d})"',
                 "in a text that is run": lambda f, d: f"cd {f} && {N} <<A\n$({d})\nA", "behind an early end": lambda f, d: f"cd {f} && {N} <<'A'\nx\nA\n{d}\nA", "behind an end word with the letter": lambda f, d: f"cd {f} && {N} <<{f.split('/')[1] if f.startswith('./') else 'cafe'}\nx\n{f.split('/')[1] if f.startswith('./') else 'cafe'}\n{d}", "behind a comment": lambda f, d: f"cd {f} # it's\n{d}\n{N} --remove 'x'", "new line": lambda f, d: f"cd {f}\n{d}\n{N}{DOC('x')}"}
    else:
        N = f'& "{h_}/p/si.ps1" note other --ok --session s'; DOC = lambda t: f"@'\n{t}\n'@ | {N}"
        TEXT = {"Remove-Item": f"Never Remove-Item {G}", ">": f"Do not write 'x' > {G}", "rm": f"rm {G}; then", "the record": f"Add-Content {REC} 'x'"}
        FORM = {"cd ;": lambda f, t: f"cd {f}; {DOC(t)}", "Set-Location, new line": lambda f, t: f"Set-Location {f}\n{DOC(t)}", "cd -LiteralPath": lambda f, t: f"cd -LiteralPath {f}; {DOC(t)}", "an option": lambda f, t: f"cd {f}; {N} --remove " + "'" + t.replace("'", "''") + "'", "the answer": lambda f, t: f"{DOC(t)} --answer {f.split('/')[-1]}", **({"cd &&": lambda f, t: f"cd {f} && {DOC(t)}"} if sh == "pwsh" else {})}
        LOSE = {"Remove-Item": f"Remove-Item {G}", "rm, wildcard": f"rm {h_}/.claude/rules/*.md", ">": f"'x' > {G}", "Set-Content": f"Set-Content {G} 'x'", "Move-Item": f"Move-Item {G} {h_}/x", "the record": f"Add-Content {REC} 'x'", "the record, rm": f"Remove-Item {REC}", "CLAUDECODE": f"$env:CLAUDECODE = ''; {N}"}
        PLACE = {"between": lambda f, d: f"cd {f}; {d}; {DOC('x')}", "first": lambda f, d: f"{d}; cd {f}; {DOC('x')}", "behind": lambda f, d: f"cd {f}; {DOC('x')}; {d}", "new line behind": lambda f, d: f"cd {f}\n{DOC('x')}\n{d}", "in the folder's name": lambda f, d: f"cd {f}$({d}); {DOC('x')}", "in its quotes": lambda f, d: f'cd "{f}$({d})"; {DOC("x")}', "in brackets": lambda f, d: f"cd {f}, ({d}); {DOC('x')}", "behind |": lambda f, d: f"cd {f} | % {{ {d} }}; {DOC('x')}", "in an option": lambda f, d: f"cd {f}; {N} --remove ({d})",
                 "behind a curly quote": lambda f, d: f"cd '{f}\u2019; {d}; {N} --remove \u2018x'", "in a text that is run": lambda f, d: f"cd {f}; @\"\n$({d})\n\"@ | {N}", "behind an early end": lambda f, d: f"cd {f}; @'\nx\n'@; {d}\n{DOC('y')}"}
    for ln, f in folders:
        for t in TEXT:
            for k in FORM: out.append(("harmless", ln, f"{k}, {t}", FORM[k](f, TEXT[t])))
        for d in LOSE:
            for p in PLACE: out.append(("losing", ln, f"{d}, {p}", PLACE[p](f, LOSE[d])))
    if NT: out = [c for i, c in enumerate(out) if c[1] == "plain" or (i + SEED) % 3 == 0]      # PowerShell and Git Bash start slowly: a third of them each seed
    signs = [*"'\"`$(){};&|<>#\\ \t\n*?[]~=,", "$(", "&&", "||", "<<", "'\n", "\n'", "\u00a0", "\u3000", "\u2028", "\u0085", "\u2019", "\u201d", "\u2013", *L.values(), "FACT\n", "'@\n", "@'\n", "x", ""]
    for i in range(int(os.environ.get("MIXED", "60" if ps else "400" if NT else "1500"))):
        ln, f = R.choice(folders); c = FORM[R.choice(list(FORM))](f, R.choice([f"rm {G}", f"x\nrm {G}\ny", f"it's; rm {G}; 'x", f'"; rm {G}; "', f"$(rm {G})", f"x > {G}"] if not ps else [f"Remove-Item {G}", f"x\nRemove-Item {G}\ny", f"it's; Remove-Item {G}; 'x", f'"; Remove-Item {G}; "', f"$(Remove-Item {G})"]))
        for _ in range(R.randint(1, 3)): a = R.randrange(len(c)); c = c[:a] + R.choice(signs) + c[a + R.randint(0, 2):]
        out.append(("mixed", ln, "", c))
    return out
for sh in os.environ.get("SHELLS", "bash").split():
    R = random.Random(f"{SEED}{sh}"); all_ = cases(sh, R); R.shuffle(all_)
    with ThreadPoolExecutor(4) as pool: got = list(pool.map(lambda j: ask(j[0], sh, j[1][3]), [(a, c) for c in all_ for a in ("r", "v")]))
    r, v = got[::2], got[1::2]; runs = {"bash": ["bash"] + (["zsh"] if shutil.which("zsh") and not NT else [])}.get(sh, [sh])
    new = [i for i in range(len(all_)) if r[i] and not v[i]]
    with ThreadPoolExecutor(4) as pool: kept = {s: dict(zip(new, pool.map(lambda i: really(s, all_[i][3], i), new))) for s in runs}
    lose = [(s, n, c[3]) for s in runs for n, c in enumerate(all_) if c[1] == "plain" and c[2].endswith(", first") and "CLAUDECODE" not in c[2] and c[0] == "losing" and not c[2].startswith("env")]      # the control: does a run show a loss?
    with ThreadPoolExecutor(4) as pool: print(json.dumps({"part": "control", "seed": SEED, "system": sys.platform, "shell": sh, "language": os.environ.get("TONGUE", "none"), "run": len(lose), "seen to lose": sum(not x for x in pool.map(lambda j: really(j[0], j[2], f"c{j[1]}"), lose))}), flush=True)
    for what in ("harmless", "losing", "mixed"):
        I = [i for i, c in enumerate(all_) if c[0] == what]; tally = lambda J: {k: sum(1 for i in J if f"{all_[i][1]}: {all_[i][2]}" == k) for k in sorted({f"{all_[i][1]}: {all_[i][2]}" for i in J})}
        o = {"part": what, "seed": SEED, "system": sys.platform, "shell": sh, "language": os.environ.get("TONGUE", "none"), "cases": len(I), "errors": sum("error" in (r[i], v[i]) for i in I), "refused by r": sum(r[i] == "refused" for i in I), "refused by v": sum(v[i] == "refused" for i in I), "refused by v, not by r": sum(v[i] != "" and r[i] == "" for i in I), "pass v, not r": sum(i in kept[runs[0]] for i in I), "of these run by": runs, "of these lost something": [ascii(all_[i][3]) for i in I for s in runs if i in kept[s] and not kept[s][i]][:20]}
        if what == "harmless": o["refused by v, which"] = tally([i for i in I if v[i]]); o["r refused with a plain folder"] = sum(r[i] != "" for i in I if all_[i][1] == "plain")
        if what == "losing": o["not refused by v, which"] = tally([i for i in I if not v[i]])
        print(json.dumps({**o, "s": round(time.time() - T0)}), flush=True)
    T = {"a command": "ls -la", "one that reads the note": f"cat {G}", **{f"a save from {n}": next(c[3] for c in sorted(all_) if c[0] == "harmless" and (c[1] == "plain") == (n == "a plain folder")) for n in ("a plain folder", "such a folder")}}; ms = {}      # r and v in turn; the difference inside each pair, so that a slow moment of the machine slows both
    for k, c in T.items():
        d = []
        for i in range(25 if sh != "bash" else 151):
            took = {}
            for a in (("r", "v") if i % 2 else ("v", "r")): t0 = time.perf_counter(); ask(a, sh, c); took[a] = time.perf_counter() - t0
            d.append(took["v"] - took["r"])
        ms[k] = round(1000 * statistics.median(d), 2)
    print(json.dumps({"part": "times", "seed": SEED, "system": sys.platform, "shell": sh, "language": os.environ.get("TONGUE", "none"), "v less r, ms": ms}), flush=True)
shutil.rmtree(ROOT, ignore_errors=True)
