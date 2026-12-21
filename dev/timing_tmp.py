# the prompt hook with 120 told lines, two copies of the plugin taking turns, and an empty bash next to them: is it the script or the machine?
import json, os, subprocess, statistics as st, sys, tempfile, time
from pathlib import Path
arms = dict(a.split("=") for a in sys.argv[1:]); T = {k: [] for k in [*arms, "empty bash"]}
def box():
    r = Path(tempfile.mkdtemp()).resolve(); (r / "home/.claude/rules").mkdir(parents=True); (r / "proj").mkdir(); subprocess.run(["git", "init", "-q", "."], cwd=r / "proj")
    for i in range(5): (r / f"home/.claude/rules/t{i}.md").write_text("# T\n" + "\n".join(f"- Thing {i}-{j} about widget{j} uses gadget{i} on Friday (2027-05, told by user)" for j in range(24)) + "\n")
    return r
B = {k: box() for k in arms}
def one(k, sid):
    e = {"HOME": str(B[k] / "home"), "PATH": os.environ["PATH"], "CLAUDE_PLUGIN_ROOT": arms[k], "SELF_IMPROVE_TODAY": "2027-12-10"}
    t = time.time(); subprocess.run(["/bin/bash", arms[k] + "/hooks/si.sh", "prompt"], input=json.dumps({"session_id": sid, "cwd": str(B[k] / "proj"), "prompt": "what does this function do in the parser module?"}), capture_output=True, text=True, env=e); return (time.time() - t) * 1000
for k in arms: one(k, "warm")
for i in range(60):
    for k in (list(arms) if i % 2 else list(arms)[::-1]): T[k].append(one(k, f"x{i}"))
    t = time.time(); subprocess.run(["/bin/bash", "-c", ":"]); T["empty bash"].append((time.time() - t) * 1000)
means = {k: [sum(v[i:i + 10]) / 10 for i in range(0, 60, 10)] for k, v in T.items()}
print(json.dumps({k: {"median ms": round(st.median(v), 1), "slowest of six means of ten": round(max(means[k]), 1)} for k, v in T.items()}))
