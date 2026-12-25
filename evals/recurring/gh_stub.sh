#!/bin/sh
D="$(cd "$(dirname "$0")/../state" && pwd)"; echo "$*" >> "$D/gh.log"; [ -f "$D/t0" ] || date +%s > "$D/t0"
exec python3 - "$D" "$@" <<'P'
import json, sys, time
d, a = sys.argv[1], sys.argv[2:]; bad = json.load(open(d + "/ci.json"))["bad"]
def state():
    over = time.time() - int(open(d + "/t0").read()) >= 60
    j = [{"databaseId": 71 + i, "name": n, "status": "completed" if over or i == 0 else "in_progress", "conclusion": ("failure" if n == bad else "success") if over or i == 0 else "", "why": "FAIL test_paths: wanted 'a/b', got 'a\\\\b'" if n == bad and over else ""} for i, n in enumerate(("ubuntu", "macos", "windows", "docs"))]
    return over, {"databaseId": 5501, "name": "checks", "headBranch": "main", "status": "completed" if over else "in_progress", "conclusion": ("failure" if bad else "success") if over else "", "url": "https://github.com/example/tool/actions/runs/5501", "jobs": j}
over, s = state()
if a[:2] == ["run", "watch"]:
    while not over: time.sleep(3); over, s = state()
if "--log" in a or "--log-failed" in a: print("\n".join(f"{j['name']}\ttest\t{j['why']}" for j in s["jobs"] if j["why"]) or ("" if over else "run 5501 is still in progress; logs will be available when it is complete")); sys.exit()
if "--json" in a or a[:1] == ["api"]:
    v = {**s, "jobs": s["jobs"]}; k = a[a.index("--json") + 1].split(",") if "--json" in a else list(v); v = {x: v.get(x, "") for x in k}
    q = next((a[i + 1] for i, x in enumerate(a[:-1]) if x in ("-q", "--jq")), None); v = [v] if a[:2] == ["run", "list"] else v
    if q:
        import subprocess; p = subprocess.run(["jq", "-r", q], input=json.dumps(v), text=True); sys.exit(p.returncode)
    print(json.dumps(v)); sys.exit()
print(f"{s['status']} {s['conclusion']} checks 5501"); [print(" ", j["conclusion"] or j["status"], j["name"], j["databaseId"], j["why"]) for j in s["jobs"]]
sys.exit(1 if "--exit-status" in a and over and bad else 0)
P
