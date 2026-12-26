#!/usr/bin/env python3
"""Near forms of a password in round brackets, and ids in a pair (row 68), and harmless ids (row 69): what do two versions of the guard say?  probe.py <plugin r> <plugin v>, from the top of the repo, with SEED and FORMS

FORMS is the file of sentences beside this one: forms-trial.json while the change is made, forms-count.json for the count. Made-up values only. Prints counts and sentences, no values.
In bash, and on Windows also in both PowerShells. One line of JSON per part, shell and version."""
import json, os, random, re, statistics, subprocess, sys, tempfile, time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
NT = os.name == "nt"; BASH = r"C:\Program Files\Git\bin\bash.exe" if NT else "/bin/bash"; HERE = Path(__file__).resolve().parent
ARMS = {a: Path(sys.argv[i]).resolve() for a, i in (("r", 1), ("v", 2))}; SEED = int(os.environ.get("SEED", "1")); rnd = random.Random(f"349 {SEED}"); FILE = os.environ.get("FORMS", "forms-trial.json")
HOME = Path(tempfile.mkdtemp(prefix="rnd-")); ENV = {**os.environ, "HOME": str(HOME), "USERPROFILE": str(HOME)}; F = json.loads((HERE / FILE).read_text(encoding="utf-8"))
AN = "abcdefghijkmnopqrstuvwxyzABCDEFGHJKLMNPQRSTUVWXYZ23456789"; HEX = "0123456789abcdef"
sys.path.insert(0, "dev"); import test_secret_guard as tg
SEC = ["password", "API key", "deploy token", "client secret", "passphrase", "access token", "admin password", "signing key"]
IDS = ["id/uuid", "workspace/id", "--workspace-id", "workspace-id-prod", "id/ref", "tenant/id", "uuid/id", "--tenant-id", "run-id-staging", "project/id"]
WHY = ["the API key was revoked", "the old token expired", "the password was changed", "the secret was rotated", "the credential ran out"]


def value(n, signs=""):      # letters of both kinds and two digits or more, in any order
    while True:
        v = "".join(rnd.choice(AN) for _ in range(n)); v = v[:n // 2] + signs + v[n // 2:]
        if sum(c.isdigit() for c in v) >= 2 and re.search("[a-z]", v) and re.search("[A-Z]", v): return v


def ask(engine, plugin, tool, text, home="/home/kr/.claude/rules/gateway.md"):
    cmd = [BASH, (plugin / "hooks/secret-guard.sh").as_posix()] if engine == "bash" else [engine, "-NoProfile", "-NonInteractive", "-ExecutionPolicy", "Bypass", "-File", str(plugin / "hooks/win/secret-guard.ps1")]
    q = json.dumps({"tool_name": tool, "tool_input": {"file_path": home, "content": text} if tool == "Write" else {"command": text}}, ensure_ascii=False).encode()
    t = time.perf_counter(); p = subprocess.run(cmd, input=q, capture_output=True, env=ENV)
    if p.returncode or p.stderr.strip(): return None, 0
    return b'"deny"' in p.stdout, 1000 * (time.perf_counter() - t)


def many(engine, arm, items):
    with ThreadPoolExecutor(3) as ex: return [d for d, _ in ex.map(lambda x: ask(engine, ARMS[arm], *x), items)]


say = lambda **k: print(json.dumps({**k, "seed": SEED, "file": FILE}, ensure_ascii=False), flush=True)
fill = lambda t, **k: re.sub(r"\{([svhiuw])\}", lambda m: k[m[1]], t)
uuid = lambda: "-".join("".join(rnd.choice(HEX) for _ in range(n)) for n in (8, 4, 4, 4, 12))
PER = 4      # of each sentence, with other words and values each time; the short form of a value and the long one by turns
def secret(short):      # as in experiment 304: short values for passwords only, for the guard asks 16 signs of a key, in brackets or not
    s = rnd.choice(SEC); return {"s": s, "v": value(rnd.choice((12, 16)), rnd.choice(("", "", "-", "!"))) if short and "pass" in s else value(rnd.choice((20, 24, 32)))}
round_ = [(t, fill(t, **secret(n % 2))) for t in F["round"] for n in range(PER)]
remark = [(t, fill(t, s=rnd.choice(SEC), h="".join(rnd.choice(HEX) for _ in range(rnd.choice((8, 12, 40)))))) for t in F["remark"] for _ in range(PER)]
ident = [(t, fill(t, i=rnd.choice(IDS), u=uuid(), w=rnd.choice(WHY))) for t in F["id"] for _ in range(PER)]
# What the guard stops today has to stay stopped: secrets beside a path, a pair or an option that holds an id, in a note and in a command; and all of its own test's
KEEP = [("Bash", f"cd ~/.claude/rules && ./put {x} '{rnd.choice(SEC)}: {value(16)}' notes.md") for x in ("--uuid 5", "id/uuid", "/srv/id/uuid", "--build-id to", "ab3_id_9.md", "-i workspace-id-prod") for _ in range(5)]
KEEP += [("Write", x) for _ in range(10) for x in (f"- see workspace/id, the {rnd.choice(SEC)} is {value(20)}", f"- {rnd.choice(SEC)}: ({value(16)})", f"the {rnd.choice(SEC)} is ({value(24)})", f"{rnd.choice(SEC)} = ({uuid()})")] + [("Write", x) for x in (*tg.FAKE.values(), *tg.LETTERS.values(), *tg.TYPED.values())]
# also keys made of hex signs, and uuids: beside an id (the six lines that let them through in the first form of this change), and in round brackets with whatever may stand beside them
hexed = lambda n: "".join(rnd.choice(HEX) for _ in range(n))
KEEP += [("Write", x) for _ in range(5) for x in (f"- the workspace/id is on the card, the token is {hexed(32)}", f"- workspace-id-prod uses the token {hexed(32)}", f"- the id/uuid service has the api key {hexed(40)}", f"- use --client-id for the app, the client secret is {hexed(32)}", f"- tenant/id token {uuid()}", f"- private key id/uuid: the key is {hexed(40)}")]
AROUND = [("(", ")"), ("(", ")"), ("(`", "`)"), ("( ", " )"), ("((", "))"), ("(\"", "\")"), ("(see ", ")"), ("(", ", for prod)"), ("(", "; ask Mia)"), ("(`", "`, old)"), ("(<", ">)"), ("[(", ")]"), ("(\n", "\n)")]
def mixed():      # a name, a sign, a bracket and a value by chance: most are stopped by both, and none may be stopped by r alone
    a, z = rnd.choice(AROUND); v = rnd.choice((lambda: hexed(32), lambda: hexed(40), lambda: hexed(16), uuid, lambda: hexed(32).upper(), lambda: value(12), lambda: value(24), lambda: value(16, "!")))()
    return rnd.choice(("", "- ", "# Notes\n\n", "Text (a) and ")) + rnd.choice((*SEC, "key id", "workspace/id token")) + rnd.choice((":", " =", " is", "=", ":\n", " (prod):", ": the new one is", "")) + rnd.choice((" ", "", "  ")) + a + v + rnd.choice(("", "", "", ".", "/")) + z + rnd.choice(("", " and more", "\nnext line (x)"))
KEEP += [("Write", mixed()) for _ in range(150)]
old = [("Write", x) for x in [*tg.SAFE.values(), *tg.CALM.values()]]
for e in ["bash"] + (["powershell", "pwsh"] if NT else []):
    for part, items in (("round", round_), ("remark", remark), ("id", ident)):
        got = {a: many(e, a, [("Write", x) for _, x in items]) for a in ARMS}
        for a in ARMS:
            by = {t: sum(bool(x) for x, (k, _) in zip(got[a], items) if k == t) for t, _ in items}
            say(part=part, engine=e, arm=a, of=len(items), refused=sum(bool(x) for x in got[a]), errors=got[a].count(None), left=[t for t, n in by.items() if n < PER] if part == "round" else [t for t, n in by.items() if n])
        say(part=part + ", v alone", engine=e, refused_by_v_alone=sum(bool(v) and not r for r, v in zip(got["r"], got["v"])), refused_by_r_alone=sum(bool(r) and not v for r, v in zip(got["r"], got["v"])))
    got = {a: many(e, a, KEEP) for a in ARMS}; calm = {a: many(e, a, old) for a in ARMS}
    say(part="kept", engine=e, of=len(KEEP), stopped_by_r=sum(map(bool, got["r"])), stopped_by_r_alone=sum(bool(r) and not v for r, v in zip(got["r"], got["v"])), harmless=len(old), refused_by_v_alone=sum(bool(v) and not r for r, v in zip(calm["r"], calm["v"])), errors=sum(x.count(None) for x in (*got.values(), *calm.values())))

# each line of this repo with a bracket or an id that the change can touch, as the scan reads it
files = [f for f in subprocess.run(["git", "-c", "core.fsmonitor=false", "ls-files", "-z"], capture_output=True).stdout.decode().split("\0") if re.search(r"\.(md|py|sh|ps1|js|cjs|json|yml|html)$", f) and "round-349" not in f and Path(f).is_file() and Path(f).stat().st_size < 400_000]
lines = [l for f in files for l in Path(f).read_text(encoding="utf-8", errors="replace").splitlines() if len(l) < 3000 and re.search(r"[:=]\s*\(|\sis\s+\(|(?i:id|uuid|guid)[-/]|[-/](?i:id|uuid|guid)\b", l)]
def scan(arm, some):
    f = HOME / "a.md"; f.write_bytes(("\n".join(some) + "\n").encode())
    o = subprocess.run([BASH, (ARMS[arm] / "hooks/secret-guard.sh").as_posix(), "--scan", f.as_posix()], capture_output=True, text=True, encoding="utf-8", env=ENV).stdout; return {int(n) for n in re.findall(r"(?m)^.*?a\.md:(\d+): ", o)}
only = {a: {k + n - 1 for k in range(0, len(lines), 400) for n in scan(a, lines[k:k + 400])} for a in ARMS}
say(part="repo", engine="bash", of=len(lines), named_by_r=len(only["r"]), named_by_v_alone=len(only["v"] - only["r"]), named_by_r_alone=len(only["r"] - only["v"]), which=[re.sub(r"[A-Za-z0-9+/=_-]{12,}", "<...>", lines[i])[:160] for i in sorted(only["v"] - only["r"])[:5]])

# time, r and v in turn: what each call used, or on Windows, which does not say that of a program it started, the clock
def cost(arm, text):
    if NT: return ask("bash", ARMS[arm], "Write", text)[1]
    import resource; used = lambda: sum(resource.getrusage(resource.RUSAGE_CHILDREN)[:2]); a = used(); ask("bash", ARMS[arm], "Write", text); return 1000 * (used() - a)
docs = "\n".join(Path(f).read_text(encoding="utf-8", errors="replace") for f in sorted(files) if f.endswith(".md")); prose = []
while len(prose) < 3:      # 200 KB of the repo's own documents, from three places. One that is refused holds a made-up secret, and its time says nothing
    k = docs.index("\n", rnd.randrange(len(docs) - 210_000)) + 1; t = docs[k:docs.index("\n", k + 195_000)]
    if not ask("bash", ARMS["r"], "Write", t)[0]: prose.append(t)
NOTE = "- Alerts go to the channel ops-alerts (owner: Dana) (2027-04, told by user)\n"
FEW = 61 if NT else 488      # with 61, r differed from itself by up to 1.3 ms on GitHub's Macs
for name, text, n in [("a note", NOTE, FEW), ("a note with a remark", "- Wallboard password: (see 1Password, item 4) (2027-04, told by user)\n", FEW), ("a note with an id", f"- Workspace id used when the token expired: {uuid()}\n", FEW), *((f"200 KB of documents, {i}", t, 41) for i, t in enumerate(prose, 1))]:
    ms = {"r": [], "v": []}
    for i in range(n):
        for a in ("rv" if i % 2 else "vr"): ms[a].append(cost(a, text))
    say(part="time", engine="bash", what=name, pairs=n, r=round(statistics.median(ms["r"]), 1), v=round(statistics.median(ms["v"]), 1), v_less_r=round(statistics.median(v - r for r, v in zip(ms["r"], ms["v"])), 2))
