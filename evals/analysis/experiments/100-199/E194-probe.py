#!/usr/bin/env python3
"""Experiment 194: as E193-probe.py, and 200 KB pieces of the repo's own documents. python3 E194-probe.py GUARD_R GUARD_V [ROOT ...] -> one JSON line per part.
Every value is made up here from a fixed seed (SEED); nothing is saved but counts and, for the lines in files, where they stand."""
import json, os, random, re, string, subprocess, sys, time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

ARMS = {"r": sys.argv[1], "v": sys.argv[2]}; ROOTS = sys.argv[3:]
def ask(guard, text, escaped=False):
    q = json.dumps(text)
    if escaped: q = q.replace("<", "\\u003c").replace(">", "\\u003e")
    d = '{"tool_name":"Write","tool_input":{"file_path":"/home/kr/.claude/rules/note.md","content":%s}}' % q
    try: r = subprocess.run(["/bin/bash", guard], input=d, capture_output=True, text=True, env={**os.environ, "HOME": "/nonexistent"}, timeout=10)      # as hooks.json has it
    except subprocess.TimeoutExpired: return None
    return None if r.returncode else '"deny"' in r.stdout
def many(jobs):
    with ThreadPoolExecutor(max(2, (os.cpu_count() or 4) - 2)) as ex: return list(ex.map(lambda j: ask(*j), jobs))

rnd = random.Random(int(os.environ.get("SEED", 191))); AN = string.ascii_letters + string.digits
def value(kind):
    n = {"alnum": rnd.randint(20, 44), "hex": rnd.choice([32, 40, 64]), "base64": rnd.randint(24, 64), "password": rnd.randint(9, 15)}[kind]
    return "".join(rnd.choice({"hex": "0123456789abcdef", "base64": AN + "+/"}.get(kind, AN)) for _ in range(n))
SAY = ["password: %s", "The API key is %s", "token = %s", "Authorization: Bearer %s", "client_secret: %s", "The staging db password is %s"]
WRAP = {"angle": "<%s>", "brace": "{%s}", "double brace": "{{%s}}", "quoted angle": '"<%s>"', "single quoted angle": "'<%s>'"}

# 1. generated values, bare and in brackets: a bracket may not make a secret pass that is stopped without it
rows = [(k, s, value(k)) for k in ("alnum", "hex", "base64", "password") for s in SAY for _ in range(5)]
bare = {a: many([(g, s % v) for _, s, v in rows]) for a, g in ARMS.items()}
out = {"part": "values", "n": len(rows), "bare": {a: sum(map(bool, b)) for a, b in bare.items()}}
for w, f in WRAP.items():
    q = "'" if "single" in w else '"' if "quoted" in w else ""; base = many([(ARMS["r"], s % (q + v + q)) for _, s, v in rows]) if q else bare["r"]      # the same quotes, no brackets
    for e in (False, True) if "angle" in w else (False,):
        for a, g in ARMS.items():
            got = many([(g, s % (f % v), e) for _, s, v in rows])
            out.setdefault(w + (", escaped" if e else ""), {})[a] = {k: f"{sum(1 for r, x, b in zip(rows, got, base) if r[0] == k and b and x)} of {sum(1 for r, b in zip(rows, base) if r[0] == k and b)}" for k in ("alnum", "hex", "base64", "password")}
print(json.dumps(out), flush=True)

# 2. placeholders, which have to stay allowed
P = """password: <password>|token: <your-token>|API key: <API_KEY>|password: <your password here>|token: <token from 1Password>|password=<PASSWORD>|Authorization: Bearer <access_token>
api_key: <sk-ant-...>|token: <ghp_your_token_here>|password: {{ vault_db_password }}|password: ${DB_PASSWORD}|secret: <client-secret-2>|token: <GITHUB_TOKEN_2024>|password: {password}
token: <base64-token>|key: <sha256sum>|API key: <key1>|password: {db1_password}|token: {{ item1.token }}|secret: <oauth2-client-secret>|password: <min-12-characters>|key: <s3-bucket-key>
password: {{ lookup('env', 'DB2_PASSWORD') }}|token: ${{ secrets.NPM_TOKEN_V2 }}|password: <see 1Password item 42>|API key: {OPENAI_API_KEY_2}|credentials: <arn:aws:iam::123456789012:role/deploy>|key: <ed25519-public-key>""".replace("\n", "|").split("|")
print(json.dumps({"part": "placeholders", "n": len(P), **{a: [p for p, x in zip(P, many([(g, p) for p in P])) if x is not False] for a, g in ARMS.items()},
                  "escaped": {a: [p for p, x in zip(P, many([(g, p, True) for p in P])) if x is not False] for a, g in ARMS.items()}}), flush=True)

# 3. real lines that hold a bracket and the name of a secret: which does only the new guard refuse?
NAME = re.compile(r"key|secret|token|passw|passphrase|pwd|credential|bearer", re.I); BR = re.compile(r"[<{][^<>{}]*[0-9][^<>{}]*[>}]"); lines = {}
for root in ROOTS:
    for f in sorted(Path(root).rglob("*")):
        if len(lines) >= 6000 or not f.is_file() or ".git/" in str(f) or f.suffix in (".svg", ".woff2", ".png", ".pyc", ".gz"): continue
        try: t = f.read_text(encoding="utf-8")
        except Exception: continue
        for i, l in enumerate(t.split("\n"), 1):
            if 8 < len(l) < 600 and NAME.search(l) and BR.search(l): lines.setdefault(l.strip(), f"{f.name}:{i}")
L = list(lines); r, v = (many([(g, l) for l in L]) for g in ARMS.values())
print(json.dumps({"part": "lines in files", "n": len(L), "refused": {"r": sum(map(bool, r)), "v": sum(map(bool, v))}, "only v": [lines[l] for l, a, b in zip(L, r, v) if b and not a], "only r": [lines[l] for l, a, b in zip(L, r, v) if a and not b]}), flush=True)

# 4. time: an ordinary note, and 100 KB full of brackets
big = "\n".join(f"- item {i}: <td id=\"c{i}\">{{name{i}}}</td> <row{i}>" for i in range(2200)); t = {}
for a, g in ARMS.items():
    for n, text, k in (("note", "The gateway listens on 8787; token: <your-token>", 15), ("100 KB", big, 1), ("100 KB in one line", big.replace("\n", " "), 1), ("60 KB of commit ids", "\n".join(f"- <{value('hex')[:40]}> done" for _ in range(1300)), 1)):
        x = []
        for _ in range(k): t0 = time.time(); ask(g, text); x.append((time.time() - t0) * 1000)
        t[f"{n}, {a}"] = round(sorted(x)[len(x) // 2])
print(json.dumps({"part": "ms", **t}))

# 5. long texts, 30 to 200 KB, with a secret at a random place, and the same texts without it. None = over 10 seconds, when the hook is stopped and the write goes through
WORDS = "deploy the gateway on staging after tests pass see runbook then rollback on <service> {region} \"quoted\" list item number".split()
def long(i):
    size, sep = rnd.randint(30000, 200000), "\n" if i % 4 else " "      # every fourth one is a single line
    out, n = [], 0
    while n < size: l = "- " + " ".join(rnd.choice(WORDS) for _ in range(rnd.randint(4, 16))); out.append(l); n += len(l) + 1
    v = value(("alnum", "hex", "base64")[i % 3]); clean = sep.join(out); out.insert(rnd.randint(0, len(out)), SAY[i % 3] % ("<%s>" % v if i % 2 else v)); return sep.join(out), clean
pairs = [long(i) for i in range(24)]; d = {}
for a, g in ARMS.items():
    with ThreadPoolExecutor(4) as ex: got = list(ex.map(lambda t: ask(g, t), [p[0] for p in pairs])); clean = list(ex.map(lambda t: ask(g, t), [p[1] for p in pairs]))
    d[a] = {"stopped": sum(x is True for x in got), "over 10 s": sum(x is None for x in got), "clean refused": sum(x is True for x in clean), "clean over 10 s": sum(x is None for x in clean)}
print(json.dumps({"part": "long texts", "n": len(pairs), **d}))
# 6. shapes that make a pattern slow, arm v alone
T0 = {}
for n, t in {"no closing bracket": "a { b1 " * 28000, "no opening bracket": "a } b1 " * 28000, "code": 'def f(x):\n    return {"k1": x, "v": "<b>"}\n' * 4500, "nested": "{" * 60000 + "a1" + "}" * 60000, "names": "password: <a1b2> " * 12000, "escaped quotes": 'He said "yes" about C:\\dir. ' * 7000}.items():
    t0 = time.time(); x = ask(ARMS["v"], t); T0[n] = "over 10 s" if x is None else [round(time.time() - t0, 1), "refused" if x else "allowed"]
print(json.dumps({"part": "slow shapes, seconds", **T0}))
# 7. long texts as people write them, with colons, code and tables: 200 KB pieces of the repo's own documents, arm v alone. They hold made-up secrets,
# so a refusal is fine; running out of time is not.
base = Path(__file__).resolve().parents[3]; docs = "\n".join(p.read_text(encoding="utf-8") for p in sorted([*base.glob("docs/*.md"), *base.glob("dev/*.md"), base / "CHANGELOG.md", base / "README.md"]))
def piece(a):
    t0 = time.time()
    try: o = subprocess.run(["/bin/bash", ARMS["v"]], input=json.dumps({"tool_name": "Write", "tool_input": {"file_path": "/home/kr/.claude/rules/a.md", "content": docs[a:a + 200000]}}), capture_output=True, text=True, timeout=10).stdout
    except subprocess.TimeoutExpired: return [10, "over 10 s"]
    return [round(time.time() - t0, 1), "late" if "too long to be checked" in o else "refused" if '"deny"' in o else "allowed"]
with ThreadPoolExecutor(4) as ex: got = list(ex.map(piece, [rnd.randrange(len(docs) - 200000) for _ in range(12)]))
print(json.dumps({"part": "documents", "slowest": max(x[0] for x in got), **{k: sum(x[1] == k for x in got) for k in ("allowed", "refused", "late", "over 10 s")}}))
