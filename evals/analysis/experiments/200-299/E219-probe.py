"""Experiment 219: second try at the id rule. python3 E219-probe.py <plugin of r> <plugin of v>, with SEED: first E207-probe.py as it is, then sentences about ids that end in a UUID and secrets behind an id.
SET=counted: wordings written before the plan and never run until the counted run; SET=trial: those used while the variant was made. Prints counts and wordings, no values."""
import collections, json, os, random, string, subprocess, sys
from concurrent.futures import ThreadPoolExecutor
BASH = "/bin/bash" if os.name != "nt" else r"C:\Program Files\Git\bin\bash.exe"
ARMS = {"r": sys.argv[1] + "/hooks/secret-guard.sh", "v": sys.argv[2] + "/hooks/secret-guard.sh"}; SET = os.environ.get("SET", "counted"); rnd = random.Random(int(os.environ.get("SEED", "1"))); N = int(os.environ.get("N", "200")); AN = string.ascii_letters + string.digits
print(subprocess.run([sys.executable, "-I", "evals/analysis/experiments/E207-probe.py", *sys.argv[1:3]], capture_output=True, text=True, encoding="utf-8", env=os.environ).stdout, flush=True)
run_of = lambda n, s=AN: "".join(rnd.choice(s) for _ in range(n)); value = lambda: run_of(rnd.randint(9, 20)) + rnd.choice("23456789") + rnd.choice("kmpqrtw") + run_of(rnd.randint(9, 16)); uuid = lambda: "-".join(run_of(n, "0123456789abcdef") for n in (8, 4, 4, 4, 12))
ID = ["request id", "tenant id", "object id", "workspace ID", "trace id", "deployment id", "app id", "correlation id", "job id", "the client id", "account ID", "session id"]
WHO = ["app", "jdoe", "portal", "svc_deploy", "reader", "4711", "shop-web", "acme"]; USER = ["User ID", "user id", "client id", "Client ID", "login id", "tenant id", "account id", "App ID", "id"]; SEC = ["password", "Password", "client secret", "API key", "token", "secret", "access token", "pwd"]
# {i} an id, {x} something with the name of a secret in it, {u} a UUID
HARMLESS = {"trial": ["{i} is the one {x} uses: {u}", "{i}: used by {x}: {u}", "{i} is returned when {x} fails: {u}", "{i}: see the log of {x}: {u}", "{i} is what {x} reports into: {u}", "{i} is set by {x}: {u}", "{i} is shown on the page with {x}: {u}", "{i} is logged after {x} ran: {u}", "{i}: {x} writes it: {u}", "{i} of {x}: {u}"],
    "counted": ["{i} is not a secret, {x} prints it: {u}", "{i}: ask for it before {x} is changed: {u}", "{i} is needed to open a ticket about {x}: {u}", "{i} is different from the one of {x}: {u}", "{i}: found in the audit log next to {x}: {u}", "{i} is read by {x} at the start: {u}", "{i}: the same in staging, where {x} is newer: {u}", "{i} is stored beside {x} since May: {u}", "{i} that {x} sends along is {u}", "{i} = what {x} calls the owner: {u}", "{i} is wrong in the page about {x}, right is {u}", "{i}: once per run of {x}, last {u}"]}[SET]
ABOUT = {"trial": ["the token service", "the secret scanner", "the password reset", "the API key page", "the credential check", "the key rotation"], "counted": ["the secrets operator", "the token refresher", "the password policy", "the API key list", "the credential broker", "the signing key job", "the secret store", "the login token cache"]}[SET]
SECRETS = {"trial": ["{i}: {w} {s}: {v}", "'{i}' => '{w}', '{s}' => '{v}'", "{i} = {w} | {s} = {v}", "{i} `{w}`, {s} `{v}`", "{i} is {w}, {s} is {v}", "{i}={w} {s}={v}"],
    "counted": ["log in with {i}: {w} and {s}: {v}", "{i}: \"{w}\"; {s}: \"{v}\"", "Reports login, {i}: {w}, {s}: {v}", "--{i}={w} --{s}={v}", "For the portal the {i} is {w} and the {s} is {v}", "{i} := {w}, {s} := {v}", "{i}: {w}, then {s}: {v}", "{i} ({w}), {s}: {v}"]}[SET]
ok = [(f, f.format(i=rnd.choice(ID), x=rnd.choice(ABOUT), u=uuid())) for f in HARMLESS for _ in range(max(1, N // len(HARMLESS)))]; ok = [(f, t[0].upper() + t[1:]) for f, t in ok]
sec = [(f, f.format(i=rnd.choice(USER), w=rnd.choice(WHO), s=rnd.choice(SEC), v=value())) for f in SECRETS for _ in range(max(1, N // 2 // len(SECRETS)))]
def ask(guard, text):
    p = subprocess.run([BASH, guard], input=json.dumps({"tool_name": "Write", "tool_input": {"file_path": "/home/kr/.claude/rules/a.md", "content": "- " + text + "\n"}}).encode(), capture_output=True, env={**os.environ, "HOME": "/nonexistent"})
    return b'"deny"' in p.stdout
for name, guard in ARMS.items():
    for part, T in (("harmless, refused", ok), ("secrets, stopped", sec)):
        with ThreadPoolExecutor(3) as ex: got = list(ex.map(lambda t: ask(guard, t[1]), T))
        by = collections.Counter(f for (f, _), g in zip(T, got) if g == (part[0] == "h"))
        print(json.dumps({"part": f"{part}, {name}", "set": SET, "count": sum(got), "of": len(T), "refused" if part[0] == "h" else "let through": by}), flush=True)
