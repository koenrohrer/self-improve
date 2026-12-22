"""Experiment 207: an id with a value of its own does not cover the secret behind it. python3 E207-probe.py <plugin of r> <plugin of v>, with SEED. Made-up lines and the text of this repo; prints counts, times and, for lines of files, where they stand."""
import json, os, random, statistics, string, subprocess, sys, time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
BASH = "/bin/bash" if os.name != "nt" else r"C:\Program Files\Git\bin\bash.exe"
ARMS = {a: (Path(sys.argv[i]).resolve() / "hooks/secret-guard.sh").as_posix() for a, i in (("r", 1), ("v", 2))}; rnd = random.Random(int(os.environ.get("SEED", "1"))); M = int(os.environ.get("M", "4")); AN = string.ascii_letters + string.digits
def ask(a, text):
    try: p = subprocess.run([BASH, ARMS[a]], input=json.dumps({"tool_name": "Write", "tool_input": {"file_path": "/home/kr/.claude/rules/a.md", "content": "- " + text + "\n"}}, ensure_ascii=False).encode(), capture_output=True, env={**os.environ, "HOME": "/nonexistent"}, timeout=40)
    except subprocess.TimeoutExpired: return None
    return b'"deny"' in p.stdout
def many(a, T):
    with ThreadPoolExecutor(3) as ex: return list(ex.map(lambda t: ask(a, t), T))
run_of = lambda n, s=AN: "".join(rnd.choice(s) for _ in range(n)); value = lambda: run_of(rnd.randint(9, 20)) + rnd.choice("23456789") + rnd.choice("kmpqrtw") + run_of(rnd.randint(9, 16)); uuid = lambda: "-".join(run_of(n, "0123456789abcdef") for n in (8, 4, 4, 4, 12))
who = lambda: rnd.choice(["app", "jdoe", "portal", "svc_deploy", "reader", "4711", "shop-web", "acme"]); ID = ["User ID", "user id", "client id", "Client ID", "login id", "tenant id", "account id", "App ID", "id"]; SEC = ["password", "Password", "client secret", "API key", "token", "secret", "access token", "pwd"]
OWN = ["{i}={w}, {s}={v}", "{i}={w};{s}={v};", "{i}: {w}, {s}: {v}", "{i} is {w} and the {s} is {v}", "{i}: {w} / {s}: {v}", '{{"{i}": "{w}", "{s}": "{v}"}}', "{i} = {w}; {s} = {v}", "Staging ({i}: {w}, {s}: {v})", "{i} (SQL): {w}, {s}: {v}", "{i} {w}, {s} {v}", "Server=db01;Database=shop;{i}={w};{s}={v}"]; BRACKET = ["Portal ({s}: {v})", "Staging gateway ({s} = {v})", "Grafana, prod ({s} {v})"]
sec = [("id with a value", f.format(i=rnd.choice(ID), w=who(), s=rnd.choice(SEC), v=value())) for f in OWN for _ in range(3 * M)] + [("in a bracket", f.format(s=rnd.choice(SEC), v=value())) for f in BRACKET for _ in range(3 * M)]
TOPIC = ["the old API key was revoked", "the token expired", "the credentials were rotated", "the password was reset", "the secret scanner ran"]; IDS = ["Request id", "Correlation id", "Trace id", "Workspace id", "Object id", "Tenant id", "Deployment id", "Session id", "Key id"]
NOTE = ["{i} returned when {t}: {u}", "{i} from the gateway, token refresh failed: {u}", "{i}, token service: {u}", "{i} of the run after {t} is {u}", "{i}: {u} ({t})", "{i}: {u}, {t} on Monday", "{i} for the token service: {u}", "{i} of the managed identity that reads the SSH keys: {u}", "API key id (not the key value) is {u}", "Portal (API token id: {u})", "user id: {w}, password: see 1Password", "client_id={w} client_secret=$PORTAL_SECRET", "User ID={w};Password=<ask the platform team>", "user id is {w} and the password is in the team vault", "Ids: tenant {u}, key id {u}", "{i}: {u}, secret name: portal-client-secret-2024", "Portal (API token: in 1Password)", "account id: {w}, password policy: 90 days", "{i}: {u}, owner: platform team, credentials in the vault"]
ok = [f.format(i=rnd.choice(IDS), t=rnd.choice(TOPIC), u=uuid(), w=who()) for f in NOTE for _ in range(2 * M)]
got = {a: many(a, [t for _, t in sec]) for a in ARMS}; fine = {a: many(a, ok) for a in ARMS}
print(json.dumps({"part": "lines", "secrets behind an id with a value": sum(k == "id with a value" for k, _ in sec), "stopped": {a: sum(bool(x) for (k, _), x in zip(sec, g) if k == "id with a value") for a, g in got.items()}, "secrets in a bracket": sum(k == "in a bracket" for k, _ in sec), "stopped there": {a: sum(bool(x) for (k, _), x in zip(sec, g) if k == "in a bracket") for a, g in got.items()},
    "stopped by r only": sum(bool(x) and not y for x, y in zip(got["r"], got["v"])), "harmless": len(ok), "refused": {a: sum(x is not False for x in f) for a, f in fine.items()}, "harmless, refused by v only": sorted({NOTE[i // (2 * M)] for i, (x, y) in enumerate(zip(fine["r"], fine["v"])) if y is not False and x is False})}), flush=True)

# lines of this repo that name an id or hold a bracket, and a secret's name: what does only v refuse?
import re
NAME = re.compile(r"key|secret|token|passw|passphrase|pwd|credential", re.I); IDW = re.compile(r"(^|[^A-Za-z])(ids?|uuid|guid)([^A-Za-z]|$)|\(", re.I); L = {}
for f in sorted(Path(".").rglob("*")):
    if f.suffix not in (".md", ".py", ".json", ".yml", ".txt", ".js", ".html") or "node_modules" in f.parts or ".git" in f.parts or f.name in ("test_secret_guard.py", "E207-probe.py", "E195-probe.py", "E193-probe.py", "E192-probe.py"): continue
    try: t = f.read_text(encoding="utf-8")
    except Exception: continue
    for i, l in enumerate(t.split("\n"), 1):
        if 12 < len(l) < 500 and NAME.search(l) and IDW.search(l): L.setdefault(l.strip(), f"{f.name}:{i}")
K = sorted(L); rnd.shuffle(K); K = K[:900 if M >= 4 else 100]; a, b = many("r", K), many("v", K)
print(json.dumps({"part": "lines of this repo", "n": len(K), "refused": {"r": sum(map(bool, a)), "v": sum(map(bool, b))}, "only v": [L[k] for k, x, y in zip(K, a, b) if y and not x][:20], "only r": [L[k] for k, x, y in zip(K, a, b) if x and not y][:20]}), flush=True)
T = {}
for n, t in {"one line": "Client id: portal, the token is in the vault", "a password": "password: " + value(), "4 KB with ids": "\n".join(f"- {rnd.choice(ID)}: {who()}, the token for {who()} is in the vault" for _ in range(70)), "30 KB with ids": "\n".join(f"- {rnd.choice(ID)}: {who()}, the token for {who()} is in the vault" for _ in range(520))}.items():
    took = {a: [] for a in ARMS}
    for i in range(5 if "30" in n else 21):
        for a in (("r", "v") if i % 2 else ("v", "r")): t0 = time.time(); ask(a, t); took[a].append(time.time() - t0)
    T[n] = {a: round(1000 * statistics.median(x), 1) for a, x in took.items()}
print(json.dumps({"part": "ms", **T}), flush=True)
