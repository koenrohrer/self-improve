"""Experiment 227: keys that stand next to ordinary words. python3 E227-probe.py <plugin of r> <plugin of v>, with SEED: first E207-probe.py as it is (lines that have to stay as they were), then made-up values with a word before or behind them, and names of files, hosts and images.
SET=counted: wordings and names written before the plan and never run until the counted run; SET=trial: those used while the variant was made. Prints counts, wordings and names, no values."""
import collections, json, os, random, subprocess, sys
from concurrent.futures import ThreadPoolExecutor
BASH = "/bin/bash" if os.name != "nt" else r"C:\Program Files\Git\bin\bash.exe"
ARMS = {"r": sys.argv[1] + "/hooks/secret-guard.sh", "v": sys.argv[2] + "/hooks/secret-guard.sh"}; SET = os.environ.get("SET", "counted"); rnd = random.Random(int(os.environ.get("SEED", "1")))
print(subprocess.run([sys.executable, "-I", "evals/analysis/experiments/E207-probe.py", *sys.argv[1:3]], capture_output=True, text=True, encoding="utf-8", env=os.environ).stdout, flush=True)
LOW, DG = "abcdefghijkmnpqrstuvwxyz", "23456789"; of = lambda n, s: "".join(rnd.choice(s) for _ in range(n))
KIND = {"by turns, 16": lambda: "".join(rnd.choice(LOW) + rnd.choice(DG) for _ in range(8)), "small letters and digits, 24": lambda: of(24, LOW + DG), "capitals and digits, 20": lambda: of(20, LOW.upper() + DG)}
WORDS = {"trial": ["deployment", "staging-gateway", "orders-prod"], "counted": ["billing-worker", "checkout", "search-index", "mobile-backend", "nightly-export"]}[SET]
SAY = {"trial": ["the token for staging is {}", "API key: {}"], "counted": ["the deploy token is {}", "access key: {}", "client_secret={}", "The API key of the shop is {}"]}[SET]
NAMES = {"trial": ["release-2026-12-08-build17", "node07-eu-west-1b", "python3.12-slim-bookworm", "ubuntu-24.04-arm64v8", "k8s-prod-eu1-node12a", "docker-registry-3b5f7a9c1d2e-layer"],
    "counted": ["postgres16-alpine3.20", "ip-10-0-12-7-eu-central-1", "web01-fra2-rack14b", "sha256-of-the-build", "backup-2026w51-day3", "nginx1.27-otel-perl", "ecdsa-p256-sha384-2025", "win11-24h2-x64-image", "api-v2beta3-client", "cache-node3-az2b", "runner-linux-arm64-22core", "layer-4f9d0c2b7a1e-base", "terraform1.9.8-darwin-arm64", "job-20261222t0915-retry2", "h100-8x-pool-a3", "redis7-cluster-0-replica1"]}[SET]
NSAY = {"trial": ["the token is on {}", "the key is kept in {}"], "counted": ["the password is rotated by {}", "the API key lives on {}", "token used by {}", "the secret is mounted in {}"]}[SET]
sec = [(k, SAY[i % len(SAY)].format(f"{x}-{w}" if i % 2 else f"{w}-{x}")) for k, g in KIND.items() for i in range(60) for x, w in [(g(), rnd.choice(WORDS))]]
ok = [(n, s.format(n)) for n in NAMES for s in NSAY]
def ask(guard, text):
    p = subprocess.run([BASH, guard], input=json.dumps({"tool_name": "Write", "tool_input": {"file_path": "/home/kr/.claude/rules/a.md", "content": "- " + text + "\n"}}).encode(), capture_output=True, env={**os.environ, "HOME": "/nonexistent"})
    return b'"deny"' in p.stdout
for name, guard in ARMS.items():
    with ThreadPoolExecutor(3) as ex: got = list(ex.map(lambda t: ask(guard, t[1]), sec + ok))
    s, n = got[:len(sec)], got[len(sec):]
    print(json.dumps({"part": f"next to words, {name}", "set": SET, "stopped": {k: sum(g for (x, _), g in zip(sec, s) if x == k) for k in KIND}, "of each": 60}), flush=True)
    print(json.dumps({"part": f"names, {name}", "set": SET, "refused": sum(n), "of": len(ok), "which": collections.Counter(x for (x, _), g in zip(ok, n) if g)}), flush=True)
