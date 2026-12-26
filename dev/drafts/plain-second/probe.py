#!/usr/bin/env python3
"""Five plain ways to tell a password (row 77) and a sixth that v leaves out, and harmless texts that look like them: what do two versions of the guard say?  probe.py <plugin r> <plugin v>, from the top of the repo, with SEED and FORMS

FORMS is a file of sentences beside this one: forms-fourth.json for a trial (the sentences of 351's count, with 174 harmless ones more), forms-count.json for the count. Made-up values only. Prints counts and sentences, no values.
In bash, and on Windows also in both PowerShells. One line of JSON per part, shell and version."""
import json, os, random, re, statistics, subprocess, sys, tempfile, time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
NT = os.name == "nt"; BASH = r"C:\Program Files\Git\bin\bash.exe" if NT else "/bin/bash"; HERE = Path(__file__).resolve().parent
ARMS = {a: Path(sys.argv[i]).resolve() for a, i in (("r", 1), ("v", 2))}; SEED = int(os.environ.get("SEED", "1")); rnd = random.Random(f"357 {SEED}"); FILE = os.environ.get("FORMS", "forms-fourth.json")
HOME = Path(tempfile.mkdtemp(prefix="pln-")); ENV = {**os.environ, "HOME": str(HOME), "USERPROFILE": str(HOME)}; F = json.loads((HERE / FILE).read_text(encoding="utf-8"))
AN = "abcdefghijkmnopqrstuvwxyzABCDEFGHJKLMNPQRSTUVWXYZ23456789"; HEX = "0123456789abcdef"; WORDS = "falcon river copper meadow winter tulip harbor pixel gravel bamboo lantern walnut saddle pepper anchor".split()
sys.path.insert(0, "dev"); sys.dont_write_bytecode = True; import test_secret_guard as tg
say = lambda **k: print(json.dumps({**k, "seed": SEED, "file": FILE}, ensure_ascii=True), flush=True)
run_of = lambda n, s=AN: "".join(rnd.choice(s) for _ in range(n)); word = lambda: rnd.choice(WORDS)


def value(kind):      # the ways people and programs make a password
    if kind == "mixed": return run_of(rnd.randint(4, 8)) + rnd.choice("23456789") + rnd.choice("kmpqR") + rnd.choice("23456789") + run_of(rnd.randint(2, 6))
    if kind == "word, number": return word().capitalize() + str(rnd.randint(22, 98)) + rnd.choice(["", "!", "#"])
    if kind == "word, year": return word().capitalize() + str(rnd.randint(2015, 2027)) + rnd.choice(["", "!"])
    if kind == "two words": return word() + rnd.choice("!%+") + word().capitalize() + str(rnd.randint(2, 99))
    return word().capitalize() + str(rnd.randint(22, 98)) + word()


def ask(plugin, text):      # one real call of the hook in bash
    q = json.dumps({"tool_name": "Write", "tool_input": {"file_path": "/home/kr/.claude/rules/gateway.md", "content": text}}, ensure_ascii=False).encode(); t = time.perf_counter()
    p = subprocess.run([BASH, (plugin / "hooks/secret-guard.sh").as_posix()], input=q, capture_output=True, env=ENV)
    return None if p.returncode or p.stderr.strip() or b"too long to be checked" in p.stdout else b'"deny"' in p.stdout, 1000 * (time.perf_counter() - t)


def powershell(shell, plugin, texts):      # the rules alone, many texts in one process
    s, f, o = HOME / "p.ps1", HOME / "in.txt", HOME / "out.txt"; f.write_bytes("\n".join(json.dumps(t, ensure_ascii=False)[1:-1] for t in texts).encode() + b"\n")
    s.write_text("param($a, $b)\n. '%s'\n[IO.File]::WriteAllLines($b, [string[]]@(foreach ($l in [IO.File]::ReadAllLines($a)) { $script:Since = [DateTime]::Now; Find-InEscaped $l }))\n" % (plugin / "hooks/win/find-secret.ps1"))
    p = subprocess.run([shell, "-NoProfile", "-ExecutionPolicy", "Bypass", "-File", str(s), str(f), str(o)], capture_output=True, check=True); assert not p.stderr.strip(), p.stderr[:900]
    out = o.read_text(encoding="utf-8").split("\n")[:-1]; o.unlink(); assert len(out) == len(texts), (shell, len(out), len(texts)); return [None if "in time" in x else bool(x.strip()) for x in out]


def many(engine, arm, texts):
    if engine != "bash": return powershell(engine, ARMS[arm], texts)
    with ThreadPoolExecutor(3) as ex: return [d for d, _ in ex.map(lambda t: ask(ARMS[arm], t), texts)]


KINDS = ["mixed", "word, number", "word, year", "two words", "word, number, word"]
sec = [(k, f, kind, value(kind)) for k, L in F["secret"].items() for f in L for kind in KINDS]
known = many("bash", "r", [f"the password is {v}" for *_, v in sec]); sec = [x for x, o in zip(sec, known) if o]      # what the guard lets through in "the password is ..." is another matter
say(part="values", of=len(known), that_r_stops_behind_is=len(sec))
data = next(Path("evals").rglob("e150_lines.json")).parent
OURS = [f"{x} = " + "8f14e45fceea167a" "5a36dedd4bea2543" * 2 for x in ("token (sha256)", "deploy key (SHA-256)", "token (checksum)")]
kept = [*(x for x in tg.SAFE.values() if x not in OURS), *tg.CALM.values()] + [r["line"] for f in ("e150", "e151", "e152", "e153") for r in json.loads((data / f"{f}_lines.json").read_text(encoding="utf-8"))["rows"] if r["kind"] != "a"]      # without the three checksums that the change adds to the test, by their exact text: r refuses them, and they have a part of their own
old = [*tg.FAKE.values(), *tg.LETTERS.values(), *tg.TYPED.values()]
sums = [f"{n} ({h}){s}{run_of(k, HEX)}" for n in ("token", "deploy key", "API key", "secret") for h, k in (("sha256", 64), ("SHA-256", 64), ("md5", 32), ("checksum", 40)) for s in (" = ", ": ")]
nosum = [f"{n} ({h}){s}{run_of(32, HEX)}" for n in ("token", "deploy token", "client secret") for h in ("staging", "prod, shared", "new") for s in (" = ", ": ")]
# v asks each line for the letters of the names first, so the names are asked in every spelling too, with ordinary lines around: a secret that r stops there has to be stopped by v
NAME = re.compile(r"(?i)passphrase|passw(?:or)?d|pwd|pw|secret|token|key|credentials?|auth|verifier|salt|nonce|seed|login"); mix = lambda s: "".join(c.upper() if i % 2 else c.lower() for i, c in enumerate(s))
cased = ["# Gateway\n- It listens on 8787\n" + NAME.sub(lambda m: how(m.group()), x) + "\n- Releases go out on Tuesdays" for x in dict.fromkeys(old + [f.replace("{v}", v) for _, f, _, v in sec if rnd.random() < .2] + [f"{n}{s}{run_of(24)}" for n in "password passwd pwd db_pw secret client_secret token api_key credential auth verifier salt nonce seed".split() for s in (": ", " = ", " is ")]) for how in (str.upper, str.lower, str.capitalize, mix)]
# each line of this repo with one of the words in it, and the line behind it
files = [f for f in subprocess.run(["git", "-c", "core.fsmonitor=false", "ls-files", "-z"], capture_output=True).stdout.decode().split("\0") if re.search(r"\.(md|py|sh|ps1|js|cjs|json|yml|html)$", f) and "drafts/plain-" not in f and f not in ("dev/test_secret_guard.py", "plugin/hooks/secret-guard.sh", "plugin/hooks/win/find-secret.ps1") and Path(f).is_file() and Path(f).stat().st_size < 400_000]
seen = {}
for f in files:
    L = Path(f).read_text(encoding="utf-8", errors="replace").splitlines()
    for i, l in enumerate(L):
        if len(l) < 3000 and re.search(r"(?i)passw|passphrase|login", l): seen.setdefault((l + "\n" + "".join(L[i + 1:i + 2]))[:4000], f"{f}:{i + 1}")
repo = list(seen)
for e in ["bash"] + (["powershell", "pwsh"] if NT else []):
    a, b = (many(e, x, [f.replace("{v}", v) for _, f, _, v in sec]) for x in ARMS)
    for k in F["secret"]:
        I = [i for i, x in enumerate(sec) if x[0] == k]; year = [i for i in I if k == "square" and sec[i][2] == "word, year"]; I = [i for i in I if i not in year]      # a word and a year in square brackets is a source; told, not judged
        left = {}
        for i in I:
            if not b[i]: left[sec[i][1]] = left.get(sec[i][1], 0) + 1
        say(part="secret", engine=e, form=k, of=len(I), r=sum(map(bool, (a[i] for i in I))), v=sum(map(bool, (b[i] for i in I))), only_r=sum(bool(a[i]) and not b[i] for i in I), errors=sum(b[i] is None for i in I), left=left, **({"word and year": [sum(map(bool, (b[i] for i in year))), len(year)]} if year else {}))
    for part, T in (("harmless", F["harmless"]), ("checksum", sums), ("kept", kept), ("repo", repo), ("no checksum", nosum), ("older secrets", old), ("other spellings", cased)):
        a, b = many(e, "r", T), many(e, "v", T); new = [t for t, x, y in zip(T, a, b) if y and not x]; gone = [t for t, x, y in zip(T, a, b) if x and not y]
        say(part=part, engine=e, of=len(T), r=sum(map(bool, a)), v=sum(map(bool, b)), only_v=len(new), only_r=len(gone), errors=a.count(None) + b.count(None), which=[(seen[t] if part == "repo" else t[:160]) for t in new[:12]] if part in ("harmless", "kept", "repo") else [], lost=[seen[t] if part == "repo" else i for i, t in enumerate(T) if t in gone][:12])

# time, r and v in turn: what each call used, or on Windows, which does not say that of a program it started, the clock
def cost(arm, text):
    if NT: return ask(ARMS[arm], text)[1]
    import resource; used = lambda: sum(resource.getrusage(resource.RUSAGE_CHILDREN)[:2]); a = used(); ask(ARMS[arm], text); return 1000 * (used() - a)
docs = "\n".join(Path(f).read_text(encoding="utf-8", errors="replace") for f in sorted(files) if f.endswith(".md")); prose = []
while len(prose) < 4:      # 200 KB of the repo's own documents, from four places. One that is refused holds a made-up secret, and its time says nothing
    k = docs.index("\n", rnd.randrange(len(docs) - 210_000)) + 1; t = docs[k:docs.index("\n", k + 195_000)]
    if ask(ARMS["r"], t)[0] is False: prose.append(t)
talk = "\n".join(rnd.choice([f"- The login page of shop {i} was changed to the new look, see ticket {i}", f"- Password policy {i}: ask Dana / Sam, it reads like a novel [OPS-{i}]", f"- Passwords of team {i} are in the vault, 2 people can read them", f"- {i} is the number of the passphrase page"]) for i in range(420))      # 30 KB in which each line has one of the words
for name, text, n in [("a note", "- Alerts go to the channel ops-alerts (owner: Dana) (2027-04, told by user)\n", 61), ("a note with the word", "- The wallboard password was changed to a longer one, item 4 in the vault (2027-04, told by user)\n", 61), ("30 KB of lines with the words", talk, 9), *((f"200 KB of documents, {i}", t, 9) for i, t in enumerate(prose, 1))]:
    ms = {"r": [], "v": []}; said = {ask(ARMS["v"], text)[0]}
    for i in range(n):
        for a in ("rv" if i % 2 else "vr"): ms[a].append(cost(a, text))
    say(part="time", what=name, pairs=n, r=round(statistics.median(ms["r"]), 1), v=round(statistics.median(ms["v"]), 1), v_less_r=round(statistics.median(v - r for r, v in zip(ms["r"], ms["v"])), 2), v_by_r=round(statistics.median(v / r for r, v in zip(ms["r"], ms["v"])), 3), v_said=sorted(map(str, said)))
