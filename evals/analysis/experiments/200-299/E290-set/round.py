#!/usr/bin/env python3
"""A password in round brackets: does the guard stop it, does the scan name it, and what else is refused?  round.py <plugin r> <plugin v>, from the top of the repo, with SEED

SET=trial: the wordings used while v was made; SET=counted: others, which v had not met when the plan was written. Made-up values only. Prints counts, wordings and times, no values."""
import json, os, random, re, statistics, subprocess, sys, tempfile, time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
BASH = "/bin/bash" if os.name != "nt" else r"C:\Program Files\Git\bin\bash.exe"
ARMS = {a: (Path(sys.argv[i]).resolve() / "hooks/secret-guard.sh").as_posix() for a, i in (("r", 1), ("v", 2))}
SEED = int(os.environ.get("SEED", "1")); rnd = random.Random(SEED); T = os.environ.get("SET", "trial") == "trial"
HOME = Path(tempfile.mkdtemp(prefix="sbrk-")); ENV = {**os.environ, "HOME": str(HOME), "USERPROFILE": str(HOME)}
AN = "abcdefghijkmnopqrstuvwxyzABCDEFGHJKLMNPQRSTUVWXYZ23456789"
sys.path.insert(0, "dev"); import test_secret_guard as tg


def value(n, signs=""):      # letters of both kinds and two digits or more, in any order
    while True:
        v = "".join(rnd.choice(AN) for _ in range(n)); v = v[:n // 2] + signs + v[n // 2:]
        if sum(c.isdigit() for c in v) >= 2 and re.search("[a-z]", v) and re.search("[A-Z]", v): return v


def ask(g, text):
    q = json.dumps({"tool_name": "Write", "tool_input": {"file_path": "/home/kr/.claude/rules/gateway.md", "content": text}}, ensure_ascii=False).encode()
    t = time.perf_counter(); o = subprocess.run([BASH, g], input=q, capture_output=True, env=ENV).stdout; return b'"deny"' in o, 1000 * (time.perf_counter() - t)


def scan(g, lines, name="a.md"):      # the numbers of the lines the scan names
    f = HOME / name; f.write_bytes(("\n".join(lines) + "\n").encode())
    o = subprocess.run([BASH, g, "--scan", f.as_posix()], capture_output=True, text=True, encoding="utf-8", env=ENV).stdout
    return {int(n) for n in re.findall(r"(?m)^.*?" + re.escape(name) + r":(\d+): ", o)}, bool(re.search(r"(?m):\d+ to \d+: ", o))


def many(g, texts):
    with ThreadPoolExecutor(3) as ex: return [d for d, _ in ex.map(lambda t: ask(g, t), texts)]


say = lambda **k: print(json.dumps({**k, "set": "trial" if T else "counted", "seed": SEED}), flush=True)

# 1: a value in round brackets behind ":", "=" or "is"; the same lines with <...>, which the guard has known since 0.2.118
SHORT = ["Grafana login is viewer, password: ({})", "password: ({})", "the wiki password is ({})", "DB password = ({})"] if T else \
        ["Login for the label printer: admin, password: ({})", "- passphrase: ({})", "The password of the test tenant is ({}), ask Dana before you use it", "SFTP password=({})", "Password for the wallboard: ({}) (2027-04, told by user)"]
LONG = ["the deploy token is ({})", "API key: ({})"] if T else ["Signing secret of the shop: ({})", "access token = ({})", "The API key of the search service is ({})"]
items = [(s, value(rnd.choice((10, 12, 16)), rnd.choice(("", "", "-", "!", "#")))) for s in SHORT for _ in range(60 // len(SHORT))] + [(s, value(rnd.choice((24, 32, 40)))) for s in LONG for _ in range(42 // len(LONG))]
ROUND = [s.format(v) for s, v in items]; ANGLE = [s.replace("({})", "<{}>").format(v) for s, v in items]
for a, g in ARMS.items():
    got, was = many(g, ROUND), many(g, ANGLE); named, rough = scan(g, ROUND)
    say(part="round", arm=a, of=len(items), stopped=sum(got), in_angle=sum(was), scan=len(named), rough=rough, by={s: f"{sum(x for x, (k, _) in zip(got, items) if k == s)} of {sum(k == s for _, (k, _) in zip(got, items))}" for s in SHORT + LONG})

# 2: remarks in round brackets behind the same words
NAMES = ["password: {}", "the password is {}", "token: {}", "API key = {}", "client secret: {}"] if T else ["Password for the wallboard: {}", "passphrase = {}", "the deploy token is {}", "access key: {}", "SFTP password is {} for now", "secret: {} (2027-04, told by user)"]
REMARKS = ["(see 1Password)", "(none)", "(1Password)", "(KV-1234)", "(rotated 2027-04)", "(env GRAFANA_PW_2)", "(GRAFANA_PW_2)", "(8 to 64 signs)", "(base64)", "(sha256)", "(v2.1)", "(AES-256-GCM)"] if T else \
          ["(in the vault, item wallboard-2)", "(kv/prod/wallboard-2027)", "(OPS-20417)", "(changed 2027-04-01)", "(optional)", "(min. 12 characters)", "(${SFTP_PW_2})", "(process.env.SFTP_PW_2)", "(ask team-platform-2)", "(ed25519)", "(same as in 2026)", "(https://wiki.example.com/x/ops-2027)",
           "(Bitwarden)", "(1password://ops/wallboard)", "(not set)", "(TOTP, 6 digits)", "(HS256)", "(os.environ['SFTP_PW2'])", "(await getToken2(ctx))", "(2FA)", "(RS256)", "(PBKDF2-SHA256)", "(argon2id)", "(\"\")", "(x509)", "(oauth2-proxy)", "(user1/user2)", "(q3-2027)"]
OTHER = ["password (the old one) is in the vault", "the token (v2) is rotated by ops", "the API key (see 1Password) is read at start"] if T else \
        ["the password (the one of 2026) is in the vault", "call login(user, password=(prompt2()))", "the secret (SFTP_PW_2) is set by CI", "token count = (n1 + n2) * 4", "the key is (a, b1) in the join", "const tokens = (line2.match(re) || []).length", "auth: (cb1, cb2) => cb1(null)", "if (token === (prev1 ?? next2)) return"]
calm = [n.format(r) for n in NAMES for r in REMARKS] + OTHER
for a, g in ARMS.items():
    got = many(g, calm); named, _ = scan(g, calm); say(part="remarks", arm=a, of=len(calm), refused=sum(got), named=len(named), which=[c for c, x in zip(calm, got) if x])

# 3: every harmless text the repo has: the tables of the guard's own test, the lines recorded for experiments 150 to 153, and each line of each file of this repo, as the scan reads it
data = next(Path("evals").rglob("e150_lines.json")).parent
kept = [("the guard's test", x) for x in [*tg.SAFE.values(), *tg.CALM.values()]] + [("recorded", r["line"]) for f in ("e150", "e151", "e152", "e153") for r in json.loads((data / f"{f}_lines.json").read_text(encoding="utf-8"))["rows"] if r["kind"] != "a"]
got = {a: many(g, [x for _, x in kept]) for a, g in ARMS.items()}
say(part="kept", of=len(kept), refused={a: sum(x) for a, x in got.items()}, only_v=[k + ": " + x for (k, x), r, v in zip(kept, got["r"], got["v"]) if v and not r], only_r=sum(r and not v for r, v in zip(got["r"], got["v"])))
files = [f for f in subprocess.run(["git", "-c", "core.fsmonitor=false", "ls-files", "-z"], capture_output=True).stdout.decode().split("\0") if re.search(r"\.(md|py|sh|ps1|js|cjs|json|yml|html)$", f) and Path(f).is_file() and Path(f).stat().st_size < 400_000]
lines = [(f, i, l) for f in files for i, l in enumerate(Path(f).read_text(encoding="utf-8", errors="replace").splitlines(), 1) if "(" in l and re.search(r"[:=]\s?\(|\sis\s\(", l) and len(l) < 3000]      # the change can only touch a line with one of these
only = {a: set() for a in ARMS}
for a, g in ARMS.items():
    for k in range(0, len(lines), 400): only[a] |= {k + n - 1 for n in scan(g, [l for _, _, l in lines[k:k + 400]])[0]}
say(part="repo", files=len(files), of=len(lines), named={a: len(x) for a, x in only.items()}, only_v=[f"{lines[i][0]}:{lines[i][1]}" for i in sorted(only["v"] - only["r"])], only_r=len(only["r"] - only["v"]))

# 4: the 40 planted secrets of experiment 196, with its own script: as it is, and with round brackets in place of <...>
probe = next(Path("evals/analysis/experiments").rglob("E196-probe.py")).read_text(encoding="utf-8"); here = 'Path(__file__).resolve().parents[1] / "data"'; assert here in probe and '"password: <%s>"' in probe
if os.name != "nt":      # it was written for a Mac and Linux
    for form in ("password: <%s>", "password: (%s)"):
        q = HOME / "planted.py"; q.write_text(probe.replace(here, f"Path({str(data.resolve())!r})").replace('"password: <%s>"', f'"{form}"'), encoding="utf-8")
        for a, g in ARMS.items():
            p = subprocess.run([sys.executable, "-B", str(q), g], capture_output=True, text=True, env={**ENV, "SEED": str(SEED)}); o = json.loads(p.stdout.splitlines()[0]) if p.stdout else {}
            say(part="planted", form=form.replace("%s", "x"), arm=a, **{k: o.get(k) for k in ("planted", "found", "clean lines", "clean named", "a value printed")}, **({} if o else {"error": p.stderr[-300:]}))

# 5: time, r and v in turn, the difference inside each pair. Processor time, which does not count what else the machine does; Windows does not give it for a program that was started, so there it is the clock
def cost(plugin, text):
    if os.name == "nt": return ask(plugin, text)[1]
    import resource; used = lambda: sum(resource.getrusage(resource.RUSAGE_CHILDREN)[:2]); a = used(); ask(plugin, text); return 1000 * (used() - a)
CODE = "\n".join(f"const x{i} = (a{i} || b) => call(x, (y{i}), z); // token: (none)" for i in range(420))
NOTE = "- Alerts go to the channel ops-alerts (owner: Dana) (2027-04, told by user)\n"
for name, text, n in (("a note", NOTE, 101), ("a note with a remark", "- Wallboard password: (see 1Password) (2027-04, told by user)\n", 101), ("30 KB of notes", NOTE * 400, 25), ("30 KB of code with brackets", CODE, 25)):
    ms = {"r": [], "v": []}
    for i in range(n):
        for a in ("rv" if i % 2 else "vr"): ms[a].append(cost(ARMS[a], text))
    say(part="time", what=name, pairs=n, r=round(statistics.median(ms["r"]), 1), v=round(statistics.median(ms["v"]), 1), v_less_r=round(statistics.median(v - r for r, v in zip(ms["r"], ms["v"])), 2))
