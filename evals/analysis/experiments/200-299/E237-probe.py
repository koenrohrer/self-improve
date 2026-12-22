"""Experiment 237: a key inside a program that a command runs. python3 E237-probe.py <plugin of r> <plugin of v>, with SEED: first E207-probe.py as it is (lines that have to stay as they were, and the time), then commands that write a made-up key into a notes file, and harmless commands.
SET=counted: commands and sentences written before the plan and never run until the counted run; SET=trial: those used while the variant was made. Prints counts and the names of the commands, no values."""
import collections, json, os, random, subprocess, sys
from concurrent.futures import ThreadPoolExecutor
BASH = "/bin/bash" if os.name != "nt" else r"C:\Program Files\Git\bin\bash.exe"
ARMS = {"r": sys.argv[1] + "/hooks/secret-guard.sh", "v": sys.argv[2] + "/hooks/secret-guard.sh"}; SET = os.environ.get("SET", "counted"); rnd = random.Random(int(os.environ.get("SEED", "1")))
print(subprocess.run([sys.executable, "-I", "evals/analysis/experiments/E207-probe.py", *sys.argv[1:3]], capture_output=True, text=True, encoding="utf-8", env=os.environ).stdout, flush=True)
AN = "abcdefghijkmnopqrstuvwxyzABCDEFGHJKLMNPQRSTUVWXYZ23456789"; key = lambda: "".join(rnd.choice(AN) for _ in range(rnd.choice((20, 24, 32, 40))))
F, H = "~/.claude/rules/gateway.md", "/home/kr/.claude/rules/gateway.md"
SAY = {"trial": ["token: {}", "token is {}", "API key is {}", "client_secret={}"], "counted": ["the deploy token is {}", "access key: {}", "client_secret = {}", "The API key of the shop is {}", "password for the mail relay: {}"]}[SET]
WRITE = {"trial": {"sed": "sed -i 's/^- old/- @/' " + F, "python": "python3 -c \"open('" + H + "','a').write('- @')\"", "node": "node -e \"require('fs').appendFileSync('" + H + "','- @')\""},
    "counted": {"sed, another mark": "sed -i.bak 's#^- old.*#- @#' " + F, "sed, a line put in": "sed -i '/^# Gateway/a\\\n- @' " + F, "perl": "perl -0pi -e 's/- old/- @/' " + F,
        "python, with open": "python3 - <<'X'\nwith open('" + H + "', 'a') as f:\n    f.write('- @\\n')\nX", "python, a line replaced": "python3 - <<'X'\nfrom pathlib import Path\np = Path('" + H + "')\np.write_text(p.read_text().replace('- old', '- @'))\nX",
        "python, an f-string": "python3 -c \"open('" + H + "', 'a').write(f'- @')\"", "python, print": "python3 -c 'print(\"- @\", file=open(\"" + H + "\", \"a\"))'", "node": "node -e \"require('fs').writeFileSync('" + H + "', '- @')\"",
        "ruby": "ruby -e \"File.write('" + H + "', '- @', mode: 'a')\"", "awk": "awk '{sub(/old/, \"@\"); print}' " + F + " > x && mv x " + F}}[SET]
CALM = {"trial": ["GATEWAY_TOKEN", "read from the vault"], "counted": ["read from the vault at kv/data/prod/gateway", "in GATEWAY_TOKEN_STAGING", "${GATEWAY_TOKEN}", "rotated every 90 days (owner: platform team)", "kept in 1Password, item gateway-prod-2026", "the one described in docs/setup-guide-for-staging.md"]}[SET]
def ask(guard, tool, text):
    i = {"command": text} if tool == "Bash" else {"file_path": H, "content": text}
    p = subprocess.run([BASH, guard], input=json.dumps({"tool_name": tool, "tool_input": i}).encode(), capture_output=True, env={**os.environ, "HOME": "/nonexistent"}); return b'"deny"' in p.stdout
# a sentence counts when r stops it in a plain write to the same file: what is asked is whether the command hides it
sec, drawn = [], 0
for n, c in WRITE.items():
    k = 0
    while k < 10:
        t = SAY[k % len(SAY)].format(key()); drawn += 1
        if ask(ARMS["r"], "Write", "- " + t + "\n"): sec.append((n, c.replace("@", t))); k += 1
ok = [(n, c.replace("@", s.format(h))) for n, c in WRITE.items() for i, h in enumerate(CALM) for s in (SAY[i % len(SAY)], SAY[(i + 2) % len(SAY)])]
print(json.dumps({"part": "drawn", "set": SET, "sentences": drawn, "used": len(sec)}), flush=True)
for name, guard in ARMS.items():
    with ThreadPoolExecutor(3) as ex: got = list(ex.map(lambda t: ask(guard, "Bash", t[1]), sec + ok))
    s, h = got[:len(sec)], got[len(sec):]
    print(json.dumps({"part": f"commands, {name}", "set": SET, "stopped": sum(s), "of": len(sec), "by command": {n: sum(g for (x, _), g in zip(sec, s) if x == n) for n in WRITE}}), flush=True)
    print(json.dumps({"part": f"harmless commands, {name}", "set": SET, "refused": sum(h), "of": len(ok), "which": collections.Counter(x for (x, _), g in zip(ok, h) if g)}), flush=True)
