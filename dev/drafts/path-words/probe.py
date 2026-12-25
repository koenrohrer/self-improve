#!/usr/bin/env python3
"""A path with a word such as "build" or "id" in it stands before a key: does the guard stop it, and does such a word of its own still cover what follows?  probe.py <plugin r> <plugin v>, from the top of the repo, with SEED

SET=trial: the wordings used while v was made; SET=counted: others. Asks bash and, on Windows, both PowerShells. Made-up values only. Prints counts, wordings and times, no values."""
import json, os, random, re, statistics, subprocess, sys, tempfile, time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
NT = os.name == "nt"; BASH = r"C:\Program Files\Git\bin\bash.exe" if NT else "/bin/bash"
ARMS = {a: Path(sys.argv[i]).resolve() for a, i in (("r", 1), ("v", 2))}; SEED = int(os.environ.get("SEED", "1")); rnd = random.Random(SEED); T = os.environ.get("SET", "trial") == "trial"
HOME = Path(tempfile.mkdtemp(prefix="idp-")); ENV = {**os.environ, "HOME": str(HOME), "USERPROFILE": str(HOME)}
AN = "abcdefghijkmnopqrstuvwxyzABCDEFGHJKLMNPQRSTUVWXYZ23456789"; HEX = "0123456789abcdef"
sys.path.insert(0, "dev"); sys.dont_write_bytecode = True; import test_secret_guard as tg
run_of = lambda n, s=AN: "".join(rnd.choice(s) for _ in range(n)); value = lambda: run_of(rnd.randint(9, 20)) + rnd.choice("23456789") + rnd.choice("kmpqrtw") + run_of(rnd.randint(9, 16)); uuid = lambda: "-".join(run_of(n, HEX) for n in (8, 4, 4, 4, 12))
say = lambda **k: print(json.dumps({**k, "set": "trial" if T else "counted", "seed": SEED}, ensure_ascii=True), flush=True)


def ask(plugin, tool, text):      # one real call of the hook in bash
    ti = {"file_path": "/home/kr/.claude/rules/gateway.md", "content": text} if tool == "Write" else {"command": text}
    q = json.dumps({"tool_name": tool, "tool_input": ti}, ensure_ascii=False).encode(); t = time.perf_counter()
    o = subprocess.run([BASH, (plugin / "hooks/secret-guard.sh").as_posix()], input=q, capture_output=True, env=ENV).stdout; return b'"deny"' in o, 1000 * (time.perf_counter() - t)


def powershell(shell, plugin, texts):      # the shared rules, many texts in one process
    s, f, o = HOME / "p.ps1", HOME / "in.txt", HOME / "out.txt"; f.write_bytes("\n".join(json.dumps(t, ensure_ascii=False)[1:-1] for t in texts).encode() + b"\n")
    s.write_text("param($a, $b)\n. '%s'\n[IO.File]::WriteAllLines($b, [string[]]@(foreach ($l in [IO.File]::ReadAllLines($a)) { $script:Since = [DateTime]::Now; Find-InEscaped $l }))\n" % (plugin / "hooks/win/find-secret.ps1"))
    subprocess.run([shell, "-NoProfile", "-ExecutionPolicy", "Bypass", "-File", str(s), str(f), str(o)], capture_output=True, check=True); out = o.read_text(encoding="utf-8").split("\n")[:-1]
    assert len(out) == len(texts), (shell, len(out), len(texts)); o.unlink(); return [bool(x.strip()) for x in out]


ENGINES = ["bash"] + (["powershell", "pwsh"] if NT else [])
def many(engine, arm, pairs):
    if engine != "bash": return powershell(engine, ARMS[arm], [t for _, t in pairs])
    with ThreadPoolExecutor(3) as ex: return [d for d, _ in ex.map(lambda p: ask(ARMS[arm], *p), pairs)]


# 1: secrets behind a path, a file name or an option with such a word in it, in a text with "for" or "of"
OTHER = re.sub(r"\(.*?\)\?\)\?", "", re.search(r"local OTHER='(.*)'", (ARMS["v"] / "hooks/secret-guard.sh").read_text(encoding="utf-8")).group(1)).split("|")
IDW = lambda: rnd.choice(["build", "ticket", "ref", "hash", "id"] if T else [w for w in OTHER if w not in ("build", "ticket", "ref", "hash", "id")])
NAME = {"trial": [lambda: f"{run_of(3, HEX)}_{IDW()}_{rnd.randint(1, 99)}", lambda: f"{rnd.randint(1, 9)}{IDW()}{rnd.randint(1, 9)}", lambda: f"my {IDW()} {rnd.randint(1, 9)}", lambda: IDW()],
        "counted": [lambda: f"{IDW()}-{run_of(4, HEX)}", lambda: f"tenant_{IDW()}", lambda: f"x.{IDW()}.{rnd.randint(1, 9)}", lambda: f"{IDW()}_map", lambda: f"by {IDW()} 2/x"]}["trial" if T else "counted"]
CMD = ["Set-Content '/home/kr/.claude/rules/{n}/x.md' '{s}: {v}'", "Set-Content -Path \"/home/kr/.claude/rules/{n}.md\" -Value \"the {s} is {v}\"", "Add-Content /home/kr/.claude/rules/{n}.md '{s}: {v}'", "Set-Content 'C:\\Users\\kr\\.claude\\rules\\{n}.md' '{s}: {v}'",
       "cd ~/.claude/rules && Set-Content {n}.md '{s}: {v}'", "cd ~/.claude/rules && ./put --{o} 5 '{s}: {v}' x.md", "python3 -c \"open('/home/kr/.claude/rules/{n}.md','a').write('{s}: {v}')\""] if T else \
      ["Out-File -FilePath '/home/kr/.claude/rules/{n}.md' -InputObject '{s} = {v}'", "tee -a ~/.claude/rules/{n}/notes.md <<< '{s}: {v}'", "sed -i '' -e '$a\\' ~/.claude/rules/{n}.md; printf '%s\\n' '{s}: {v}' >> ~/.claude/rules/a.md", "[IO.File]::AppendAllText(\"$HOME\\.claude\\rules\\{n}.md\", \"{s}: {v}\")",
       "node -e \"require('fs').appendFileSync('/home/kr/.claude/rules/{n}.md', 'the {s} is {v}')\"", "cp ./{n}/a.md ~/.claude/rules/a.md && echo '{s}: {v}' >> ~/.claude/rules/a.md", "~/.claude/skills/x/run.sh --{o}=5 '{s} is {v}'"]
NOTE = ["in /srv/{n}/app the {s}: {v}", "`config/{n}.yml` holds the {s}: {v}", "https://x.example/{n}/3 with the {s} {v}", "{n}.yml has the {s}: {v}"] if T else ["The file ~/work/{n}/settings.toml has the {s}: {v}", "See {n}.json, {s} = {v}", "http://10.0.0.7:8080/{n}/list wants the {s}: {v}", "Copied from C:\\work\\{n}\\app.env, the {s} is {v}"]
FOR = ["use this for the gateway ", "what we use for the shop ", "one of the "] if T else ["new value for the deploy ", "the one for the billing ", "copy of the staging "]
SEC = ["token", "password", "API key", "client secret", "access token"]
def fill(f):
    n = rnd.choice(NAME)()
    while " " in n and not re.search("['\"`][^'\"` ]*{n}", f): n = rnd.choice(NAME)()      # a path with blanks stands in quotes
    return f.replace("{n}", n).replace("{o}", rnd.choice(["my-", "", "x-"]) + IDW()).replace("{s}", rnd.choice(FOR) + rnd.choice(SEC)).replace("{v}", value())
sec = [(f, ("Write" if f in NOTE else "Bash", fill(f))) for f in CMD + NOTE for _ in range(12)]
# 2: an id of its own, with a path, a file name or an option beside it; and the sentences of experiments 207 and 219 about ids
ID = ["Request id", "Tenant id", "Trace id", "Correlation ID", "Workspace id", "The object id", "The deployment ID", "The app's client id", "Job id", "UUID", "The guid"]
PATHS = {"trial": ["/v1/apps/{id}/start", "/srv/ab3_id_9/app", "https://x.example/id/3", "config/my-id.yml", "deploy --run-id 5"], "counted": ["GET /users/{id}/sessions", "C:\\work\\id_7\\run.log", "https://portal.example/tenants/id/9?tab=2", "./id-map.json", "sync --uuid 7 --all"]}["trial" if T else "counted"]
WHY = ["the old API key was revoked", "the token expired", "the credentials were rotated", "the secret scanner ran"] if T else ["the password was reset", "the token service restarted", "the signing key job failed", "the credential check was red"]
FINE = ["{i} returned by {p} when {w}: {u}", "{i} in {p} after {w}: {u}", "{i} ({p}) from the day {w} is {u}", "From {p}: {i} of the run in which {w}: {u}"] if T else ["{i} that {p} printed after {w} = {u}", "{p} logs it as {i}, last seen when {w}: {u}", "{i}, see {p}, on the day {w}: {u}", "{i} `{p}` gave before {w} is {u}"]
ok = [(f, ("Write", "- " + f.replace("{i}", rnd.choice(ID)).replace("{p}", rnd.choice(PATHS)).replace("{w}", rnd.choice(WHY)).replace("{u}", rnd.choice([uuid, uuid, lambda: run_of(32, HEX), lambda: "OPS-" + run_of(5, "123456789")])()))) for f in FINE for _ in range(40)]
WORD = ["Ticket", "Build", "Commit hash", "The run", "Release tag", "Issue"] if T else ["Incident", "The job", "SHA-256 checksum", "Pipeline run", "Trace", "Change request"]
WHAT = ["{i} in {p} for the {s}: {u}", "{i} ({p}) for the new {s}: {u}", "{i} 42 of the {s} job, see {p}: {u}", "From {p}: {i} for the {s} is {u}"] if T else ["{i} from {p} about the {s}: {u}", "{p} shows the {i} for the {s} = {u}", "{i}_7 `{p}` for the {s}: {u}", "{i} tracking the {s} in {p}: {u}"]
ok += [(f, ("Write", "- " + f.replace("{i}", rnd.choice(WORD)).replace("{p}", rnd.choice(PATHS)).replace("{s}", rnd.choice(SEC)).replace("{u}", rnd.choice([uuid, lambda: run_of(32, HEX), lambda: run_of(40, HEX), lambda: "OPS-" + run_of(5, "123456789")])()))) for f in WHAT for _ in range(40)]
PAIR = ["Request id/uuid", "workspace/id", "--workspace-id", "workspace-id-prod,", "tenant/id"] if T else ["Tenant uuid/id", "project/id", "--tenant-id", "run-id-staging,", "id/ref"]
ok += [("an id in a pair", ("Write", f"- {rnd.choice(PAIR)} {rnd.choice(['which', 'that', 'used'])} was there when {rnd.choice(WHY)}: {uuid()}")) for _ in range(30)]
ok += [("a word in a pair", ("Write", f"- {x} for the {rnd.choice(SEC)}: {run_of(32, HEX)}")) for x in (["ticket-list", "commit/branch", "URL/link", "e-mail/address"] if T else ["issue-board", "build/run", "link/URL", "--ticket", "ref/commit"]) for _ in range(8)]
# 2b: values in round brackets, and remarks in them
ROUND = ["{s}:  ({v})", "{s}: (({v}))", "{s}: ( {v} )", "{s}: (\"{v}\")", "{s}: ({v}, for prod)", "{s} - ({v})", "{s} ({v})", "{s} is ({v})", "{s}:\n- ({v})", "{s}:\n- it is ({v})"] if T else ["{s} =  ({v})", "{s} = (({v}))", "{s}: ( {v})", "{s} is ('{v}')", "{s}: ({v}; staging only)", "{s} - ({v}, since May)", "{s} ({v}) for the shop", "{s} ( {v} )", "{s}:\n  - ({v}, for prod)", "{s}:\nthis is ({v})"]
short = lambda: run_of(5) + rnd.choice("23456789") + rnd.choice("kmpq") + rnd.choice("23456789") + run_of(5)
brk = [(f, ("Write", "- Redis " + f.replace("{s}", s).replace("{v}", rnd.choice([value, short])() if s == "password" else value()))) for f in ROUND for _ in range(8) for s in [rnd.choice(SEC)]]      # a short key passes without brackets too, so only a password is short here
REMARK = ["changed the {s} ({c})", "{s} (rotated 2027-03-04)", "{s} (see OPS-{d})", "{s} - (run {d}{d}) went red", "{s} (v2.{d}.1-beta3)", "{s}: (1Password)", "{s} ({c}, main)"] if T else ["the new {s} ({c}) went live", "{s} (until 2027-11)", "{s} (ticket SEC-{d})", "{s} - (build {d})", "{s} (Python 3.{d})", "{s}: (vault item 7)", "{s} (sha256 {c})", "{s} (max 64 characters)"]
ok += [("a remark in brackets", ("Write", "- " + f.replace("{s}", rnd.choice(SEC)).replace("{c}", run_of(rnd.choice([8, 12, 40]), HEX)).replace("{d}", str(rnd.randint(10, 9999))))) for f in REMARK for _ in range(8)]
X = Path("evals/analysis/experiments/200-299")
def older(name, end, keep):      # the sentences of an older probe, made by its own lines
    code = (X / name).read_text(encoding="utf-8").split(end)[0]; code = "\n".join(l for l in code.split("\n") if not l.startswith("print(")); g = {"__name__": "older"}; exec(code, g); return [x if isinstance(x, str) else x[1] for x in g[keep]]
ok += [("experiment 207", ("Write", "- " + x)) for x in older("E207-probe.py", "\ngot = {", "ok")] + [("experiment 219", ("Write", "- " + x)) for x in older("E219-probe.py", "\ndef ask", "ok")]
old = [("experiment 207", ("Write", "- " + x)) for x in older("E207-probe.py", "\ngot = {", "sec")] + [("experiment 219", ("Write", "- " + x)) for x in older("E219-probe.py", "\ndef ask", "sec")] + [("the guard's test", ("Write", x)) for x in tg.FAKE.values()]
# 3: every harmless text the repo has, and its lines that name such a word and a secret
data = next(Path("evals").rglob("e150_lines.json")).parent
kept = [("the guard's test", ("Write", x)) for x in [*tg.SAFE.values(), *tg.CALM.values()]] + [("recorded", ("Write", r["line"])) for f in ("e150", "e151", "e152", "e153") for r in json.loads((data / f"{f}_lines.json").read_text(encoding="utf-8"))["rows"] if r["kind"] != "a"]
files = [f for f in subprocess.run(["git", "-c", "core.fsmonitor=false", "ls-files", "-z"], capture_output=True).stdout.decode().split("\0") if re.search(r"\.(md|py|sh|ps1|js|cjs|json|yml|html)$", f) and Path(f).is_file() and not f.startswith(("dev/drafts/id-in-path/", "dev/drafts/path-words/", "dev/test_secret_guard.py"))]
seen = {}
for f in files:
    for i, l in enumerate(Path(f).read_text(encoding="utf-8", errors="replace").splitlines(), 1):
        if len(l) < 3000 and re.search(r"(?i)key|secret|token|passw|passphrase|pwd|credential", l) and re.search(r"(?i)(^|[^a-z])(" + "|".join(OTHER) + r")s?([^a-z]|$)", l): seen.setdefault(l, f"{f}:{i}")
lines = [(w, ("Write", l)) for l, w in seen.items()]

for e in ENGINES:
    for part, L in (("behind a path", sec), ("in round brackets", brk), ("older secrets", old), ("an id", ok), ("kept", kept), ("repo", lines)):
        a, b = many(e, "r", [t for _, t in L]), many(e, "v", [t for _, t in L]); by = lambda g, want: {f: sum(x == want for (k, _), x in zip(L, g) if k == f) for f in dict.fromkeys(k for (k, _), x in zip(L, g) if x == want)}
        d = {"r": sum(a), "v": sum(b), "only r": sum(x and not y for x, y in zip(a, b)), "only v": sum(y and not x for x, y in zip(a, b))}
        if part in ("behind a path", "in round brackets"): d["let through by v"] = by(b, False)
        elif part != "older secrets": d["which only v"] = [k + ": " + t[1][:160] for (k, t), x, y in zip(L, a, b) if y and not x][:12]
        say(part=part, engine=e, of=len(L), refused=d)

# 4: time, r and v in turn, the difference inside each pair. Processor time, which does not count what else the machine does; Windows does not give it for a program that was started, so there it is the clock
def cost(plugin, text):
    if NT: return ask(plugin, "Write", text)[1]
    import resource; used = lambda: sum(resource.getrusage(resource.RUSAGE_CHILDREN)[:2]); a = used(); ask(plugin, "Write", text); return 1000 * (used() - a)
ID30 = "\n".join((f"- {rnd.choice(ID)} {i} from /srv/id_{i}/log when the token expired: {uuid()}" if i % 2 else f"- {rnd.choice(WORD)} {i} from /srv/build_{i}/log for the token: {run_of(32, HEX)}") for i in range(280))      # every line reaches the rule
for what, text, n in (("a note", "- Alerts go to the channel ops-alerts (owner: Dana) (2027-04, told by user)\n", 101), ("a note with an id", f"- Request id from /srv/id_3/log when the token expired: {uuid()}\n", 101), ("30 KB with ids and paths", ID30, 15)):
    ms = {"r": [], "v": []}
    for i in range(n):
        for a in ("rv" if i % 2 else "vr"): ms[a].append(cost(ARMS[a], text))
    say(part="time", what=what, pairs=n, r=round(statistics.median(ms["r"]), 1), v=round(statistics.median(ms["v"]), 1), v_less_r=round(statistics.median(v - r for r, v in zip(ms["r"], ms["v"])), 2))
