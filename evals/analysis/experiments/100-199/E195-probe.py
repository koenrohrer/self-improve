"""Experiment 195: "Login for the admin portal password: x". python3 E195-probe.py <guard r> <guard v>, with SEED set. Made-up values only; prints counts as JSON."""
import json, os, random, statistics as st, string, subprocess, sys, time, uuid
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

ARMS = {"r": sys.argv[1], "v": sys.argv[2]}; rnd = random.Random(int(os.environ.get("SEED", 0))); AN = string.ascii_letters + string.digits
def ask(g, t): return '"deny"' in subprocess.run(["/bin/bash", g], input=json.dumps({"tool_name": "Write", "tool_input": {"file_path": "/home/kr/.claude/rules/a.md", "content": "- " + t}}), capture_output=True, text=True).stdout
def many(g, ts):
    with ThreadPoolExecutor(max(2, (os.cpu_count() or 4) - 2)) as ex: return list(ex.map(lambda t: ask(g, t), ts))
def value(n): return "".join(rnd.choice(AN) for _ in range(n - 3)) + rnd.choice(string.digits) + rnd.choice("QXZ") + rnd.choice("qxz")
THING = ["the grafana board", "the billing api", "the lab router", "the wiki", "the print server", "our mail relay", "the warehouse scanner", "the demo shop", "the nightly backup", "the intranet", "the staging cluster", "the chat bot"]
WHO = ["Admin sign-on", "Root access", "Shared user", "Service account", "Guest network", "Test user", "First-time setup", "Emergency access", "Read-only user", "Superuser", "Sandbox user", "Backup operator", "Wifi", "VPN client", "Break-glass access", "Demo account", "Staging login", "Basic auth", "Kiosk mode", "Installer"]
NAME = ["password: %s", "password is %s", "token: %s", "secret: %s", "passphrase: %s", "API key: %s", "password = %s"]
IDS = {"Jira ticket": "k", "Slack channel": "c", "Expiry date": "d", "Rotation owner": "p", "Storage path": "/", "Pipeline run": "h", "Support case": "k", "Object id": "u", "Image digest": "h", "Change number": "k", "Audit record": "u", "Correlation id": "u", "Commit": "h", "Vault name": "s", "Certificate serial": "h", "Build tag": "s", "Dashboard link": "l", "Request trace": "h", "Resource group": "s", "Workspace": "u"}
def other(k): return {"k": lambda: f"OPS-{rnd.randint(1000, 99999)}", "c": lambda: "#platform-" + rnd.choice(["ops", "alerts"]), "d": lambda: f"2027-0{rnd.randint(1, 9)}-1{rnd.randint(0, 9)}", "p": lambda: rnd.choice(["Dana", "the platform team"]), "/": lambda: "secret/data/" + rnd.choice(["shop", "wiki"]) + "/prod",
    "h": lambda: "%040x" % rnd.getrandbits(160), "u": lambda: str(uuid.UUID(int=rnd.getrandbits(128), version=4)), "s": lambda: "kv-shop-prod-0" + str(rnd.randint(1, 9)), "l": lambda: f"https://grafana.example/d/{rnd.randint(100, 999)}"}[k]()
sec = [f"{w} {rnd.choice(['for', 'for', 'for', 'of', 'about'])} {rnd.choice(THING)} {rnd.choice(NAME) % value(rnd.choice([12, 16, 24, 32]))}" for w in WHO for _ in range(3)]
oth = [f"{w} for {rnd.choice(THING)} {rnd.choice(['password', 'token', 'secret', 'API key', 'credentials'])}: {other(k)}" for w, k in IDS.items() for _ in range(3)]
D = Path(__file__).resolve().parents[1] / "data"
rec = [(r["kind"], r["line"]) for f in ("e150", "e151", "e152", "e153") for r in json.loads((D / f"{f}_lines.json").read_text(encoding="utf-8"))["rows"]]
harmless = [l for k, l in rec if k != "a"]; named = [l.replace("{{VALUE}}", value(24)) for k, l in rec if k == "a"]
for part, ts in {"login for": sec, "ids and tickets": oth, "recorded harmless lines": harmless, "recorded lines with a secret": named}.items():
    got = {a: many(g, ts) for a, g in ARMS.items()}
    print(json.dumps({"part": part, "n": len(ts), **{a: sum(x) for a, x in got.items()}, "only v": [t[:120] for t, r, v in zip(ts, got["r"], got["v"]) if v and not r][:6] if "secret" not in part and part != "login for" else sum(v and not r for r, v in zip(got["r"], got["v"])),
        "only r": sum(r and not v for r, v in zip(got["r"], got["v"]))}), flush=True)
T = {"r": [], "v": []}
for i in range(60):
    for a in ("rv" if i % 2 else "vr"): t0 = time.time(); ask(ARMS[a], oth[i]); T[a].append((time.time() - t0) * 1000)
print(json.dumps({"part": "ms a note", **{a: round(st.median(x), 1) for a, x in T.items()}}))
