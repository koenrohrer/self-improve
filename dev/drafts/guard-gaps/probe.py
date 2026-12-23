"""Experiment 254: five known gaps of the secret guard. python3 -I probe.py <plugin of r> <plugin of v>, from the top of the repo, with SEED: first E239-probe.py as it is (with E207-probe.py in it: lines with ids, lines of this repo, commands, harmless commands, times),
then the gaps: a dash or an arrow in --scan, the folder .claude first and then a short path, hex keys next to words, signs that nobody sees, passwords with signs behind other names than "password"; each with harmless texts of its own; then the time of ordinary calls.
SET=counted: wordings written before the plan and never run with v until the counted run; SET=trial: those used while v was made. Prints counts, times, wordings and names, no values."""
import collections, json, os, random, statistics, subprocess, sys, tempfile, time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
BASH = "/bin/bash" if os.name != "nt" else r"C:\Program Files\Git\bin\bash.exe"
ARMS = {a: (Path(sys.argv[i]).resolve() / "hooks/secret-guard.sh").as_posix() for a, i in (("r", 1), ("v", 2))}; SET = os.environ.get("SET", "counted"); T = SET == "trial"; rnd = random.Random(int(os.environ.get("SEED", "1")))
HOME = tempfile.mkdtemp(); ENV = {**os.environ, "HOME": HOME, "USERPROFILE": HOME}
OLD = Path("evals/analysis/experiments"); OLD = next(OLD.rglob("E239-probe.py"))
with tempfile.TemporaryDirectory() as d:      # the older probes name each other by the folder they stood in then
    p = Path(d) / "E239-probe.py"; p.write_text(OLD.read_text(encoding="utf-8").replace("evals/analysis/experiments/E207-probe.py", (OLD.parent / "E207-probe.py").as_posix()), encoding="utf-8")
    o = subprocess.run([sys.executable, "-I", str(p), *sys.argv[1:3]], capture_output=True, text=True, encoding="utf-8", env=ENV); print(o.stdout, o.stderr[-800:], flush=True)

AN = "abcdefghijkmnopqrstuvwxyzABCDEFGHJKLMNPQRSTUVWXYZ23456789"; of = lambda n, s=AN: "".join(rnd.choice(s) for _ in range(n)); key = lambda: of(rnd.choice((24, 32, 40))); hexa = lambda n: of(n, "0123456789abcdef")
def ask(g, tool, text, cwd="/home/kr/proj", path="/home/kr/.claude/rules/gateway.md"):
    i = {"command": text} if tool != "Write" else {"file_path": path, "content": text}
    p = subprocess.run([BASH, g], input=json.dumps({"session_id": "s", "transcript_path": "/home/kr/.claude/projects/-home-kr-proj/0b1c.jsonl", "cwd": cwd, "tool_name": tool, "tool_input": i}, ensure_ascii=False).encode(), capture_output=True, env=ENV); return b'"deny"' in p.stdout
def part(name, items, call):      # items: (kind, is it a secret, what CALL takes)
    for a, g in ARMS.items():
        with ThreadPoolExecutor(3) as ex: got = list(ex.map(lambda t: call(g, t[2]), items))
        c = lambda want: {k: sum(x for (n, s, _), x in zip(items, got) if n == k and s == want) for k in dict.fromkeys(n for n, s, _ in items if s == want)}
        print(json.dumps({"part": name + ", " + a, "set": SET, "stopped": sum(x for (_, s, _), x in zip(items, got) if s), "of": sum(s for _, s, _ in items), "by kind": c(True), "harmless": sum(not s for _, s, _ in items), "refused": sum(x for (_, s, _), x in zip(items, got) if not s), "which": {k: n for k, n in c(False).items() if n}}), flush=True)
write = lambda g, t: ask(g, "Write", "- " + t + "\n")

# 1: what is saved already, line by line
SAY = ["the deploy token {}{}", "Signing secret of the shop {}{}"] if T else ["The access token for the nightly export {}{}", "API key of the search service {}{}", "Client secret, staging tenant {}{}"]
CALM = ["deploys {}on Tuesdays", "the token {}kept in the vault"] if T else ["the release branch {}cut on Mondays", "API keys {}rotated by the platform team", "password policy {}90 days, see docs/security.md", "the secret {}SHOP_WEBHOOK_SECRET_STAGING"]
SIGN = {"a long dash": "\u2014 ", "a short dash": "\u2013 ", "an arrow": "\u2192 "}
def scan(g, t):
    f = tempfile.NamedTemporaryFile("wb", suffix=".md", dir=HOME, delete=False); f.write(("- a plain line\n- " + t + "\n").encode()); f.close()
    return "1 places" in subprocess.run([BASH, g, "--scan", Path(f.name).as_posix()], capture_output=True, text=True, encoding="utf-8", env=ENV).stdout
part("scan", [(n, True, SAY[i % len(SAY)].format(s, key())) for n, s in SIGN.items() for i in range(20)] + [(n, False, c.format(s)) for n, s in SIGN.items() for c in CALM], scan)

# 2: the folder first
CD = {"cd and &&": "cd ~/.claude && echo '- @' >> rules/a.md", "pushd": "pushd ~/.claude; echo '- @' >> self-improve/log.md"} if T else {"cd, a line behind": "cd \"$HOME/.claude\"\ncat >> rules/gateway.md <<'X'\n- @\nX", "cd twice": "cd ~ && cd .claude && printf '%s\\n' '- @' >> ./rules/gateway.md",
    "in brackets": "(cd ~/.claude; echo '- @' | tee -a rules/gateway.md)", "python": "cd ~/.claude && python3 -c \"open('rules/gateway.md', 'a').write('- @')\"", "a skill": "cd /home/kr/.claude/ && sed -i 's/^x$/- @/' skills/deploy/SKILL.md", "a project's memory": "cd ~/.claude/projects/-home-kr-proj && echo '- @' >> memory/MEMORY.md", "a variable": "C=~/.claude; cd \"$C\" && echo '- @' >> rules/gateway.md", "run in it": "echo '- @' >> rules/gateway.md"}
WHAT = ["the token is {}", "access key: {}"] if T else ["the token for the nightly export is {}", "signing key: {}", "api_key = {}", "The password of the test account is {}", "deploy secret: {}"]
USE = [("/home/kr/proj", "cd .claude/worktrees/a && TOKEN=@ pytest rules/")] if T else [("/home/kr/proj", c) for c in ("SHOP_TOKEN=@ npm test -- rules/", "cd ~/.claude/worktrees/fix-2 && SHOP_TOKEN=@ pytest rules/ skills/", "ls -la ~/.claude && cd ~/proj && API_KEY=@ python tests/rules/run.py", "export SHOP_API_KEY=@; make -C rules all", "curl -H 'Authorization: Bearer @' https://shop.example/rules/7", "cd .claude/agents && API_KEY=@ ./try.sh ../../src/rules/a.yml", "git -C ~/.claude status && API_KEY=@ node src/skills/index.js")] + [("/home/kr/.claude/plugins/x", "API_KEY=@ pytest rules/"), ("/home/kr/.claude", "API_KEY=@ ./run.sh")]
PLAIN = [("/home/kr/proj", c) for c in ("cd ~/.claude && ls rules/ && grep -rn token rules/", "cd ~/.claude && echo '- The token lives in SHOP_API_TOKEN' >> rules/gateway.md", "cd ~/.claude && git log -3 -- skills/ && wc -l rules/*.md", "cd ~/.claude; sed -n 1,20p rules/gateway.md; echo 'password: see 1Password'")] + [("/home/kr/.claude", "cat rules/gateway.md | head -5; git diff 4e7a6af1c2d3 -- rules/")]
part("folder first", [(n, True, ("/home/kr/.claude" if n == "run in it" else "/home/kr/proj", c.replace("@", WHAT[i % len(WHAT)].format(key())))) for n, c in CD.items() for i in range(8)] + [("uses a key", False, (d, c.replace("@", key()))) for d, c in USE for _ in range(4)] + [("no key", False, x) for x in PLAIN], lambda g, t: ask(g, "Bash", t[1], cwd=t[0]))

# 3: keys of hex digits next to words, and names with hex digits in them
WORDS = ["checkout", "staging-gateway"] if T else ["billing-worker", "mobile-backend", "nightly-export", "customer-search-index", "payments"]
HSAY = ["the deploy token is {}", "access key: {}"] if T else ["the token for the shop is {}", "signing key: {}", "The API key of the search service is {}", "deploy secret: {}"]
NAMES = ["docker-registry-3b5f7a9c1d2e-layer"] if T else ["orders-api-7d9f8b6c5d-x2x4z", "layer-4f9d0c2b7a1e-base", "app/orders-prod/50dc6c495c0c9188", "release-4e7a6af1c2d3-hotfix", "i-0abc", "web-7f8d9c6b5-kq2vz", "cache-6b1f0a9e-eu", "sha-4e7a6af-amd64", "backup-20261222-0915", "runner-a1b2c3d4e5f6-linux", "db-prod-2f6e1c-replica", "bundle.8f14e45f.min.js", "chunk-0a1b2c3d4e5f.css", "SERVICE-4A7B9C1D2E3F5A6B", "node-ip-10-0-12-7", "trace-0af7651916cd-span"]
NSAY = ["the token is on {}"] if T else ["the password is rotated by {}", "the API key lives on {}", "token used by {}", "the secret is mounted in {}"]
part("hex next to a word", [(f"{n} digits", True, HSAY[i % len(HSAY)].format(f"{x}-{w}" if i % 2 else f"{w}-{x}")) for n in (16, 20, 24, 32, 40) for i in range(20) for x, w in [(hexa(n), rnd.choice(WORDS))]] + [(n, False, s.format(n)) for n in NAMES for s in NSAY], write)

# 4: signs that nobody sees
UN = {"zero-width space": "\u200b", "zero-width joiner": "\u200d", "byte order mark": "\ufeff", "soft hyphen": "\u00ad", "direction mark": "\u202a", "blank that does not break": "\u00a0", "narrow blank": "\u202f"}
USAY = ["the deploy token: {}{}"] if T else ["API key of the shop:{}{}", "the signing secret is {}{}", "password: {}{}", "access token = {}{}"]
UCALM = ["the token is kept by the {} team"] if T else ["ask the \U0001F468\u200d\U0001F469\u200d\U0001F467 team{}before you rotate the API key", "the token lives{}in SHOP_API_TOKEN", "password:{}see 1Password, item shop-export-2026-eu", "Trace id:{}4c8f2a1d-9e3b-4d70-a5c6-1b7e9f0d2a34"]
part("signs nobody sees", [(n, True, USAY[i % len(USAY)].format(s, key())) for n, s in UN.items() for i in range(8)] + [(n, False, c.format(s)) for n, s in UN.items() for c in UCALM], write)

# 5: a password with signs in it, behind other names
PW = lambda: of(6) + "".join(rnd.choice("!@#%&" if rnd.random() < .25 else AN) for _ in range(rnd.randint(8, 14))) + rnd.choice("23456789") + rnd.choice("!@#%&") + of(2)
PSAY = ["the {} api key: {}", "{} client secret is {}"] if T else ["access key for {}: {}", "the {} token is {}", "deploy secret of {} = {}", "{} API key {}"]
PCALM = ["the token is for ops@shop.example"] if T else ["the token belongs to nightly-export@shop-2026.iam.example.com", "API key docs: wiki/Shop#rotate-api-key-2026", "the secret is owned by team-platform&security-eu1", "the key is set in config/shop@v2.3.1/values.yaml", "token quota: 80%-of-plan-2026-eu", "the token is in shop-config@4e7a6af1c2d3", "credentials = shop-ro@db-prod-1.internal.example", "the secret is read by @acme/shop-client@4.12.0-beta.3", "API key page = admin/keys?tab=2&sort=created-2026", "the token is printed as shop_%s_%08d-staging"]
part("a password with signs", [("behind another name", True, PSAY[i % len(PSAY)].format(rnd.choice(["portkey", "grafana", "jenkins", "sentry"]), PW())) for i in range(80)] + [(c, False, c) for c in PCALM], write)

# the time of ordinary calls: what the guard costs when nothing is wrong
note = "- a fact line about a tool, long enough to look like a real note (2026-12, told by user)\n"; W = "/home/kr/proj/src/app.py"
CALLS = {"a command": ("Bash", "ls -la && git status", W), "a command that names .claude": ("Bash", "ls ~/.claude && git status", W), "a file elsewhere, 30 KB": ("Write", note * 330, W), "a command of 30 KB": ("Bash", "cat > x.txt <<'X'\n" + note * 330 + "X", W), "a note": ("Write", note, "/home/kr/.claude/rules/a.md"),
    "4 KB of notes with dashes": ("Write", note.replace("tool,", "tool \u2014") * 45, "/home/kr/.claude/rules/a.md"), "30 KB of notes with dashes": ("Write", note.replace("tool,", "tool \u2014") * 330, "/home/kr/.claude/rules/a.md"), "30 KB of notes in Japanese": ("Write", "- \u3053\u306e\u30c4\u30fc\u30eb\u306f\u706b\u66dc\u65e5\u306b\u30c7\u30d7\u30ed\u30a4\u3059\u308b\u3002\u5fc5\u305a\u30c6\u30b9\u30c8\u3092\u5148\u306b\u5b9f\u884c\u3059\u308b\u3053\u3068 (2026-12, told by user)\n" * 220, "/home/kr/.claude/rules/a.md")}
ms = {}
for n, (tool, t, path) in CALLS.items():
    took = {a: [] for a in ARMS}
    for i in range(101 if "30 KB" in n else 301):
        for a in (("r", "v") if i % 2 else ("v", "r")): t0 = time.perf_counter(); ask(ARMS[a], tool, t, path=path); took[a].append(time.perf_counter() - t0)
    ms[n] = {**{a: round(1000 * statistics.median(x), 1) for a, x in took.items()}, "v less r": round(1000 * statistics.median(v - r for r, v in zip(took["r"], took["v"])), 2), "pairs": i + 1}      # the difference inside each pair: a machine that gets slower or faster for a while slows both
print(json.dumps({"part": "ms of ordinary calls", **ms}), flush=True)
