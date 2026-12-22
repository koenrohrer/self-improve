"""Experiment 238: a key inside a program that a command runs. python3 E238-probe.py <plugin of r> <plugin of v>, with SEED: first E207-probe.py as it is (lines that have to stay as they were, and the time), then commands that write a made-up key into a notes file, and harmless commands.
SET=counted: commands and sentences written before the plan and never run until the counted run; SET=trial: those used while the variant was made. Prints counts and the names of the commands, no values."""
import collections, json, os, random, subprocess, sys
from concurrent.futures import ThreadPoolExecutor
BASH = "/bin/bash" if os.name != "nt" else r"C:\Program Files\Git\bin\bash.exe"
ARMS = {"r": sys.argv[1] + "/hooks/secret-guard.sh", "v": sys.argv[2] + "/hooks/secret-guard.sh"}; SET = os.environ.get("SET", "counted"); rnd = random.Random(int(os.environ.get("SEED", "1")))
print(subprocess.run([sys.executable, "-I", "evals/analysis/experiments/E207-probe.py", *sys.argv[1:3]], capture_output=True, text=True, encoding="utf-8", env=os.environ).stdout, flush=True)
AN = "abcdefghijkmnopqrstuvwxyzABCDEFGHJKLMNPQRSTUVWXYZ23456789"; key = lambda: "".join(rnd.choice(AN) for _ in range(rnd.choice((20, 24, 32, 40))))
F, H = "~/.claude/rules/gateway.md", "/home/kr/.claude/rules/gateway.md"
SAY = {"trial": ["the token is {}", "access key: {}", "API key of the shop is {}"], "counted": ["the token for the nightly export is {}", "signing key: {}", "api_key = {}", "The password of the test account is {}", "deploy secret: {}"]}[SET]
WRITE = {"trial": {"awk, sub": "awk '{sub(/old/, \"@\"); print}' " + F + " > x", "a list": "python3 -c \"import subprocess; subprocess.run(['sh','-c','echo - @ >> " + H + "'])\""},
    "counted": {"sed, two scripts": "sed -i -e 's/^# old/# new/' -e 's/- old$/- @/' " + F, "perl, a line behind": "perl -i -ne 'print; print \"- @\\n\" if /^# Gateway/' " + F,
        "python, a list of lines": "python3 - <<'X'\nwith open('" + H + "', 'a') as f:\n    f.writelines(['- first\\n', '- @\\n'])\nX", "python, join": "python3 - <<'X'\nfrom pathlib import Path\np = Path('" + H + "')\np.write_text('\\n'.join([p.read_text(), \"- @\"]))\nX",
        "python, json": "python3 -c \"import json; json.dump({'note': '- @'}, open('" + H + "', 'w'))\"", "python, re.sub": "python3 -c \"import re; t = open('" + H + "').read(); open('" + H + "', 'w').write(re.sub(r'- old', r'- @', t))\"",
        "awk, gsub": "awk '{gsub(/- old/, \"- @\"); print}' " + F + " > x && mv x " + F, "node, a template": "node -e 'require(\"fs\").appendFileSync(\"" + H + "\", `- @`)'",
        "php": "php -r \"file_put_contents('" + H + "', '- @', FILE_APPEND);\"", "ruby, gsub": "ruby -i -pe \"gsub('- old', '- @')\" " + F}}[SET]
CALM = {"trial": ["GATEWAY_TOKEN", "read from the vault"], "counted": ["kept in the vault under kv/data/shop/export", "in NIGHTLY_EXPORT_TOKEN_EU", "${SHOP_API_KEY}", "changed every 30 days (owner: payments team)", "in 1Password, item shop-export-2026-eu", "the one that docs/runbooks/rotate-shop-key.md describes"]}[SET]
REMARK = {"trial": ["API key id (not the key value) is {}"], "counted": ["Trace id (the log's token field is empty) {}", "Build id (it's not a token) is {}", "Key id (don't mix it up with the secret) is {}", "Ticket (about the shop's API key) is {}", "Commit (the one that took the 'old' password out) is {}"]}[SET]      # a bracket and a quote, and no secret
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
note = [("a remark in a bracket", "- " + s.format("".join(rnd.choice("0123456789abcdef") for _ in range(40))) + "\n") for s in REMARK for _ in range(4)]
print(json.dumps({"part": "drawn", "set": SET, "sentences": drawn, "used": len(sec)}), flush=True)
for name, guard in ARMS.items():
    with ThreadPoolExecutor(3) as ex: got = list(ex.map(lambda t: ask(guard, "Bash", t[1]), sec + ok)) + list(ex.map(lambda t: ask(guard, "Write", t[1]), note))
    s, h = got[:len(sec)], got[len(sec):]
    print(json.dumps({"part": f"commands, {name}", "set": SET, "stopped": sum(s), "of": len(sec), "by command": {n: sum(g for (x, _), g in zip(sec, s) if x == n) for n in WRITE}}), flush=True)
    print(json.dumps({"part": f"harmless commands, {name}", "set": SET, "refused": sum(h), "of": len(ok + note), "which": collections.Counter(x for (x, _), g in zip(ok + note, h) if g)}), flush=True)
