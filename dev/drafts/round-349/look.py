# a note, r and v and r again by turns: what each call used
import json, os, resource, statistics, subprocess, sys
ARMS = {"r": sys.argv[1], "v": sys.argv[2], "c": sys.argv[1]}; H = "/tmp/lookhome"; os.makedirs(H, exist_ok=True); used = lambda: sum(resource.getrusage(resource.RUSAGE_CHILDREN)[:2])
NOTES = {"a note": "- Alerts go to the channel ops-alerts (owner: Dana) (2027-04, told by user)\n", "a note with a remark": "- Wallboard password: (see 1Password, item 4) (2027-04, told by user)\n"}
for name, text in NOTES.items():
    q = json.dumps({"tool_name": "Write", "tool_input": {"file_path": "/home/kr/.claude/rules/gateway.md", "content": text}}).encode(); ms = {a: [] for a in ARMS}
    for i in range(488):
        for a in ("rvc", "vcr", "crv", "vrc", "rcv", "cvr")[i % 6]: b = used(); subprocess.run(["/bin/bash", ARMS[a] + "/hooks/secret-guard.sh"], input=q, capture_output=True, env={**os.environ, "HOME": H}); ms[a].append(1000 * (used() - b))
    d = lambda a, k=0, n=488: round(statistics.median(x - y for x, y in zip(ms[a][k:k + n], ms["r"][k:k + n])), 2)
    print(json.dumps({"look": name, "r": round(statistics.median(ms["r"]), 1), "v": d("v"), "r again": d("c"), "v by 61": [d("v", k, 61) for k in range(0, 488, 61)], "r again by 61": [d("c", k, 61) for k in range(0, 488, 61)]}), flush=True)
