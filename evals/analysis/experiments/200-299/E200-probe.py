"""Experiment 200: does a secret that is taken out of the notes stay in the change log or in the reply? python3 E200-probe.py <plugin of r> <plugin of v>, with SEED. Made-up values, built here and never printed; counts only."""
import json, os, random, re, string, subprocess, sys, tempfile
from pathlib import Path
BASH = "/bin/bash" if os.name != "nt" else r"C:\Program Files\Git\bin\bash.exe"
ARMS = {"r": Path(sys.argv[1]).resolve(), "v": Path(sys.argv[2]).resolve()}; rnd = random.Random(int(os.environ.get("SEED", "1")))
MARK = "<!-- managed by self-improve -->"; TOOLS = ["portkey", "grafana", "stripe", "jenkins", "sentry", "vercel", "airflow", "datadog"]
an = string.ascii_letters + string.digits
def value(kind):
    n = rnd.randint(20, 40)
    v = "".join(rnd.choice({"alnum": an, "hex": "0123456789abcdef", "base64": an + "+/"}.get(kind, an + "!@#%&")) for _ in range(n if kind != "password" else rnd.randint(12, 18)))
    return "a7" + v + "Q9"
WORDS = ["the {t} api key: {v}", "{T}_TOKEN={v}", "password for {t}: {v}", "{t} client secret is {v}"]
PLAIN = ["{t} deploys need a green build on {d}", "the {t} token lives in the vault under ops/{t}", "restart {t} with make {t}-restart on {d}", "ask the {t} team before a release on {d}"]
def run(arm, home, *args, stdin=""):
    p = subprocess.run([BASH, (ARMS[arm] / "hooks/si.sh").as_posix(), *args, "--dir", str(home)], input=stdin.encode(), capture_output=True, env={**os.environ, "HOME": str(home), "USERPROFILE": str(home)}, cwd=home)
    return (p.stdout + p.stderr).decode("utf-8", "replace").replace("\r\n", "\n")
def case(arm, how, topic, line, new, look):
    """the note goes; -> (a file still holds LOOK, the reply repeats it, the log's text, the reply)"""
    with tempfile.TemporaryDirectory() as d:
        h = Path(d); f = h / ".claude/rules" / f"{topic}.md"; f.parent.mkdir(parents=True)
        f.write_bytes(f"{MARK}\n# {topic}\n- {line} (2026-11, told by user)\n- we meet about {topic} weekly (2026-11, told by user)\n".encode())
        out = run(arm, h, "note", topic, *(["--remove", line[:12]] if how == "remove" else ["--replace", line[:12]]), stdin="" if how == "remove" else new + "\n")
        log = h / ".claude/self-improve/log.md"; gone = line not in f.read_text(encoding="utf-8")
        return any(look in x.read_text(encoding="utf-8", errors="replace") for x in h.rglob("*") if x.is_file()), look in out, log.read_text(encoding="utf-8") if log.exists() else "", out, gone
count = {a: {"known to the guard": 0, "still in a file": 0, "repeated in the reply": 0, "not taken out": 0} for a in ARMS}; missed = 0; same = plain = 0
with tempfile.TemporaryDirectory() as g:
    for i in range(48):
        kind = ("alnum", "hex", "base64", "password")[i % 4]; how = ("remove", "replace")[i // 4 % 2]; t = rnd.choice(TOOLS); v = value(kind); line = WORDS[i // 8 % 4].format(t=t, T=t.upper(), v=v)
        refused = "deny" in subprocess.run([BASH, (ARMS["v"] / "hooks/secret-guard.sh").as_posix()], input=json.dumps({"tool_name": "Write", "tool_input": {"file_path": f"{g}/.claude/rules/note.md", "content": line}}).encode(), capture_output=True, env={**os.environ, "HOME": g, "USERPROFILE": g}).stdout.decode()
        if not refused: missed += 1; continue
        for a in ARMS:
            stays, said, _, _, gone = case(a, how, t, line, f"the {t} credentials live in the vault under ops/{t}", v); c = count[a]
            c["known to the guard"] += 1; c["still in a file"] += stays; c["repeated in the reply"] += said; c["not taken out"] += not gone
for i in range(24):
    t = rnd.choice(TOOLS); line = PLAIN[i % 4].format(t=t, d=rnd.choice(["fridays", "mondays", "the 1st"])); how = ("remove", "replace")[i // 4 % 2]
    got = {a: case(a, how, t, line, f"{t} moved to the new cluster", "\0")[2:] for a in ARMS}; plain += 1; same += got["r"] == got["v"] and line in got["v"][0] and got["v"][2]
print(json.dumps({"part": "secrets", **count, "not known to the guard": missed}), flush=True)
print(json.dumps({"part": "ordinary notes", "lines": plain, "same log and reply as r, old line in the log": same}), flush=True)
