#!/usr/bin/env python3
"""Does the repaired guard let anything through that the one before stops?  lines.py <plugin r> <plugin v>, with SEED and SET

The name of a secret and a value on one line, on the line before or further up, with other words between them or not; the value in round brackets, in <...>, bare, and in brackets with blanks or quotes. Asks bash and, on Windows, both PowerShells. Made-up values only. Prints counts and wordings, no values."""
import json, os, random, re, subprocess, sys, tempfile
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
NT = os.name == "nt"; BASH = r"C:\Program Files\Git\bin\bash.exe" if NT else "/bin/bash"; SEED = int(os.environ.get("SEED", "1")); rnd = random.Random(f"lines {SEED}")
ARMS = {a: Path(sys.argv[i]).resolve() for a, i in (("r", 1), ("v", 2))}; HOME = Path(tempfile.mkdtemp(prefix="sbli-")); ENV = {**os.environ, "HOME": str(HOME), "USERPROFILE": str(HOME)}
AN = "abcdefghijkmnopqrstuvwxyzABCDEFGHJKLMNPQRSTUVWXYZ23456789"
def value(n, sign):
    while True:
        v = "".join(rnd.choice(AN) for _ in range(n)); v = v[:n // 2] + sign + v[n // 2:]
        if sum(c.isdigit() for c in v) >= 2 and re.search("[a-z]", v) and re.search("[A-Z]", v): return v
NAMES = ["password", "Wiki password", "the deploy token", "API key", "client secret", "passphrase", "access key", "credentials", "DB_PASSWORD", "signing secret", "pwd", "auth token"]
SEPS = [": ", " is ", " = ", "=", ":"]
FORMS = {      # n: name, s: separator, b: the value in brackets
 "one line": {"plain": "{n}{s}{b}", "a remark between": "{n} (prod){s}{b}", "words between": "{n} for the staging console{s}{b}", "behind a list sign": "- {n}{s}{b} (2027-04, told by user)", "words in front": "Login is viewer, {n}{s}{b}", "another value before": "commit: (a81bc92d), {n}{s}{b}", "long line": "The console was moved to the new cluster in spring and everybody who works on call has to use it from now on; {n}{s}{b}"},
 "name on the line before": {"value opens the line": "{n}:\n{b}", "indented": "{n}:\n    {b}", "is": "{n}\nis {b}", "a list sign": "{n}:\n- {b}", "a label": "{n}:\nvalue: {b}", "words": "{n} of the staging console\nsince May is {b}", "table": "{n}\ncurrent = {b}"},
 "name further up": {"two lines": "{n}:\nstaging\nvalue: {b}", "blank line": "{n}:\n\n{b}", "heading": "# {n}\n\nstaging: {b}", "four lines": "{n}s of the console\n- prod: see vault\n- test: see vault\n- staging: {b}"}}
cases = [(g, k, br, f.format(n=n, s=rnd.choice(SEPS), b=o + value(rnd.choice((10, 12, 16, 24, 32)), rnd.choice(("", "", "-", "!", "#"))) + c)) for g, x in FORMS.items() for k, f in x.items() for n in NAMES for br, o, c in (("(x)", "(", ")"), ("<x>", "<", ">"), ("x", "", ""), ("( x )", "( ", " )"), ("(\"x\")", "(\"", "\")")) for _ in range(2)]


def bash(p, t):
    q = json.dumps({"tool_name": "Write", "tool_input": {"file_path": "/home/kr/.claude/rules/a.md", "content": t}}, separators=(",", ":")).encode()
    q = subprocess.run([BASH, (p / "hooks/secret-guard.sh").as_posix()], input=q, capture_output=True, env=ENV); assert q.returncode == 0 and not q.stderr, q.stderr[-300:]; return b'"deny"' in q.stdout


def powershell(shell, plugin, texts):      # the shared rules, all texts in one process
    s, f, o = HOME / "p.ps1", HOME / "in.txt", HOME / "out.txt"; f.write_bytes("\n".join(json.dumps(t, ensure_ascii=False)[1:-1] for t in texts).encode() + b"\n")
    s.write_text("param($a, $b)\n. '%s'\n[IO.File]::WriteAllLines($b, [string[]]@(foreach ($l in [IO.File]::ReadAllLines($a)) { $script:Since = [DateTime]::Now; Find-InEscaped $l }))\n" % (plugin / "hooks/win/find-secret.ps1"))
    subprocess.run([shell, "-NoProfile", "-ExecutionPolicy", "Bypass", "-File", str(s), str(f), str(o)], capture_output=True, check=True); out = o.read_text(encoding="utf-8").split("\n")[:-1]
    assert len(out) == len(texts), (shell, len(out), len(texts)); o.unlink(); return [bool(x.strip()) for x in out]


for e in ["bash"] + (["powershell", "pwsh"] if NT else []):
    got = {}
    for a, p in ARMS.items():
        if e == "bash":
            with ThreadPoolExecutor(3) as ex: got[a] = list(ex.map(lambda c: bash(p, c[3]), cases))
        else: got[a] = powershell(e, p, [c[3] for c in cases])
    T = {}; [T.setdefault(f"{g}, {k}", [0, 0]) for g, k, _, _ in cases]
    for (g, k, b, _), x, y in zip(cases, got["r"], got["v"]):
        if b == "(x)": T[f"{g}, {k}"][0] += x; T[f"{g}, {k}"][1] += y
    print(json.dumps({"part": "lines", "engine": e, "of": len(cases), "r": sum(got["r"]), "v": sum(got["v"]), "only r": sum(x and not y for x, y in zip(got["r"], got["v"])), "which only r": sorted({f"{g}, {k}, {b}" for (g, k, b, _), x, y in zip(cases, got["r"], got["v"]) if x and not y})[:8], "round brackets, r and v of 24": T, "set": os.environ.get("SET", "trial"), "seed": SEED}), flush=True)
