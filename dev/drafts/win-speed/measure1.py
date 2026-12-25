"""Where the time goes in the prompt hook on Windows, and what a program start costs there. python measure1.py <plugin>. Prints times only."""
import collections, json, os, re, shutil, statistics as st, subprocess, sys, tempfile, time
from pathlib import Path
BASH = r"C:\Program Files\Git\bin\bash.exe" if os.name == "nt" else "/bin/bash"; TMP = Path(tempfile.mkdtemp(prefix="ws-")).resolve(); SRC = Path(sys.argv[1]).resolve()
L = "gateway invoice ledger cluster schema retry webhook tenant region budget vendor payroll sandbox metric replica bucket quota digest scanner router".split()
LOG = '2026-12-09 12:00:01 ERROR "something" failed in module x, path C:\\Users\\x\n'
def plug(name, *subs):
    p = TMP / f"plugin-{name}"; shutil.copytree(SRC, p)
    for f, a, b in subs: x = p / f; t = x.read_bytes().decode(); assert a in t, a; x.write_bytes(t.replace(a, b).encode())
    for q in [p, *p.rglob("*")]: os.utime(q, (1.7e9, 1.7e9))
    return p
class Home:
    def __init__(s, plugin, name):
        s.plug = plugin; s.root = TMP / name; s.c = s.root / "home/.claude"; s.proj = s.root / "proj"; s.proj.mkdir(parents=True)
        s.put("self-improve/settings.md", "mode: auto\nloaded_notes: 8000\n"); (s.proj / "CLAUDE.local.md").write_bytes("".join(f"- Tests of part {j} need the {L[j]} fixture (2026-11, told by user)\n" for j in range(6)).encode())
        for i in range(20): s.put(("rules" if i < 8 else "self-improve/notes") + f"/topic{i}.md", "<!-- managed by self-improve -->\n# T\n" + "".join(f"- The {L[(i + j) % 20]} {L[(i * 3 + j) % 20]} of topic{i} goes to queue number {j} (2026-11, told by user)\n" for j in range(5)))
        s.run("session-start", source="startup"); s.run("page-refresh", stop_hook_active=False)
    def put(s, rel, text): p = s.c / rel; p.parent.mkdir(parents=True, exist_ok=True); p.write_bytes(text.encode())
    def env(s): return {"HOME": str(s.root / "home"), "USERPROFILE": str(s.root / "home"), "SELF_IMPROVE_TODAY": "2026-12-01", "CLAUDE_PLUGIN_ROOT": s.plug.as_posix(), "CLAUDE_CODE_DISABLE_AUTO_MEMORY": "1", "PATH": os.environ["PATH"], **{x: os.environ[x] for x in ("TEMP", "TMP", "SYSTEMROOT") if x in os.environ}}
    def run(s, *a, trace=None, **f):
        cmd = [BASH, (s.plug / "hooks/si.sh").as_posix(), *a]
        if trace: cmd = [BASH, "-c", f"exec 9>'{trace.as_posix()}'; BASH_XTRACEFD=9; PS4='+$EPOCHREALTIME ${{BASH_SOURCE##*/}}:$LINENO '; set -x; . '{(s.plug / 'hooks/si.sh').as_posix()}' {a[0]}"]
        data = json.dumps({"session_id": "s1", "cwd": s.proj.as_posix(), **f}).encode(); t = time.perf_counter(); q = subprocess.run(cmd, input=data, capture_output=True, env=s.env(), cwd=s.proj); s.ms = (time.perf_counter() - t) * 1000; s.out = q.stdout; return q
def pairs(H, base, rounds, n=3, also=None, **f):
    t = {a: [] for a in H}; o = list(H)
    for i in range(rounds):
        for a in o[i % len(o):] + o[:i % len(o)]: t[a].append(min((H[a].run("prompt", **f), H[a].ms)[1] for _ in range(n)))
    return {a: [round(st.median(t[a]), 1), *(round(st.median(y - x for x, y in zip(t[b], t[a])), 1) for b in (base, also) if b)] for a in H}
def top(h, n, **f):
    d = collections.defaultdict(list)
    for k in range(5):
        tr = TMP / "trace"; h.run("prompt", trace=tr, **f); prev = None; one = collections.Counter()
        for l in tr.read_text(encoding="utf-8", errors="replace").splitlines():
            m = re.match(r"\++(\d+[.,]\d+) (\S*?:\d+) ", l)
            if not m: continue
            at = float(m[1].replace(",", "."))
            if prev: one[prev[1]] += (at - prev[0]) * 1000
            prev = (at, m[2])
        for a, b in one.items(): d[a].append(b)
        d["all traced"].append(sum(one.values())); d["all of track.sh"].append(sum(v for a, v in one.items() if a.startswith("track.sh")))
    s = sorted(((round(st.median(v), 1), a) for a, v in d.items()), reverse=True); return s[:n]
ORD = "add a verbose flag to the export command and a test for it"; PASTE = "here is the log, what went wrong?\n" + LOG * 6000
if __name__ == "__main__":
    # A copy without the track record in this hook, and one whose two functions stand in prompt.sh, so that track.sh is not read
    track = (SRC / "hooks/lib/track.sh").read_bytes().decode(); two = track[track.index("topic_hit() {"):track.index('TRACK="$SI')]
    load = ("hooks/si.sh", "load rules prompt related track ;;", "load rules prompt related ;;"); call = '  [ "$unread$direct" != 00 ] || track_came\n'
    P = {"r": plug("r"), "none": plug("none", load, ("hooks/lib/prompt.sh", call, "")), "copy": plug("copy"), "moved": plug("moved", load, ("hooks/lib/prompt.sh", "told_touch() {", two + "told_touch() {"))}
    H = {a: Home(p, "h" + a) for a, p in P.items()}
    print(json.dumps({"part": "ordinary request, ms: median, and median of pairs against no track record", **pairs(H, "none", 60, prompt=ORD)}), flush=True)
    print("ordinary, by line", top(H["r"], 40, prompt=ORD), flush=True)
    h = Home(P["r"], "hp"); w = Home(plug("wide", ("hooks/lib/prompt.sh", "&& part=6000", "&& part=16000"), ("hooks/si.sh", '[ "$part" = 6000 ]', '[ "$part" = 16000 ]')), "hw")
    print(json.dumps({"part": "500 KB, ms", **pairs({"6000": h, "16000": w}, "6000", 10, 1, prompt=PASTE)}), flush=True)
    print("same answer", h.out == w.out); print("500 KB, 16000, by line", top(w, 60, prompt=PASTE), flush=True); print("500 KB, 6000, by line", top(h, 25, prompt=PASTE), flush=True)
    # what a start costs
    spawn = {"bash -c :": [BASH, "-c", ":"], "bash, one grep": [BASH, "-c", "grep -q x <<< y"], "bash, one awk": [BASH, "-c", "awk 'BEGIN{}'"]}
    if os.name == "nt":
        for n in ("powershell", "pwsh"): spawn[n] = [shutil.which(n), "-NoProfile", "-NonInteractive", "-ExecutionPolicy", "Bypass", "-Command", "exit 0"]
        spawn["cmd.exe"] = ["cmd.exe", "/d", "/v:on", "/c", "if", "/i", "not", r"!CD:.claude\rules=!==!CD!", "echo", "in"]
    t = {n: [] for n in spawn}
    for i in range(40):
        for n, c in spawn.items(): a = time.perf_counter(); subprocess.run(c, input=b"{}", capture_output=True, cwd=h.proj); t[n].append(1000 * (time.perf_counter() - a))
    print(json.dumps({"part": "one start, ms", **{n: round(st.median(v), 1) for n, v in t.items()}}), flush=True)
    if os.name == "nt":
        for d in ("x/.claude/rules", "x/.claude/Rules/sub", "x/a & echo hacked/.claude/rules", "x/.claude", "x/.claude/rulesets", "x/a b (1)/pro%PATH%j!CD!", "x/q ^ = , ;"):
            p = TMP / d; p.mkdir(parents=True, exist_ok=True); q = subprocess.run(spawn["cmd.exe"], input=b'{"a & echo hacked":1}\n', capture_output=True, cwd=p); print(d, q.returncode, q.stdout, q.stderr[:200])
