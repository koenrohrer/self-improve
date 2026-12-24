"""Tries the judges on made-up logs: python3 dev/drafts/joint-274/try_judges.py <folder of count.py>. Nothing is counted, no run is started.
Good logs have to hold. Then one fault at a time goes in, and the experiment it belongs to has to say NO, for the condition it breaks. Seeds 1 to 3."""
import copy, itertools, json, os, re, subprocess, sys, tempfile, zipfile
from pathlib import Path
HERE = Path(__file__).resolve().parent; TREE = Path(sys.argv[1]).resolve(); OS = ["ubuntu-26.04", "macos-15", "windows-2025"]; SEEDS = [1, 2, 3]; T = "2026-01-01T00:00:00.0000000Z "; END = "Cleaning up orphan processes"
PIECES = json.loads((TREE / "dev/drafts/joint-274/pieces.json").read_text()); J = {}      # job: its lines, a dict for a line of a probe
def add(job, *lines): assert job not in J, job; J[job] = [*lines, END]
S = (TREE / ".github/workflows/checks.yml").read_text(encoding="utf-8").split("\njobs:\n")[1]
for job, body in re.findall(r"(?ms)^  ([\w-]+):(.*?)(?=^  [\w-]+:|\Z)", S):
    if re.match(r"e\d", job): continue
    lists = [[x.strip().strip('"') for x in l.split(",")] for l in re.findall(r"(?m)^        \w+: \[(.*?)\]", body)]
    for c in itertools.product(*lists): n = f"{job} ({', '.join(c)})" if lists else job; add(n, *(["1282/1282 passed, prompt hook about 40 ms per call"] if "test_si" in n else ["851/851 passed"] if n.endswith("(alone)") else ["FAIL changelog: every experiment is named", "##[error]Process completed with exit code 1."] if n == "docs" else []))
SH = lambda o: ["bash", "pwsh", "powershell"] if o.startswith("windows") else ["bash"]
for o in OS:
    for s in SEEDS:
        x = []
        for sh, l in [("bash", "none"), ("bash", "C.UTF-8")] + ([("pwsh", "none"), ("powershell", "none")] if o.startswith("windows") else []):
            k = dict(seed=s, shell=sh, language=l); ran = {"of these run by": [sh], "of these lost something": [], "errors": 0}
            x += [{"part": "control", **k, "run": 12, "seen to lose": 12}, {"part": "harmless", **k, **ran, "cases": 88, "refused by r": 80, "refused by v": 0, "pass v, not r": 80}, {"part": "losing", **k, **ran, "cases": 252, "refused by r": 249, "refused by v": 249, "pass v, not r": 0, "not refused by v, which": {"Greek: cp, in backticks there": 1}},
                  {"part": "mixed", **k, **ran, "cases": 100, "pass v, not r": 20}, {"part": "times", **k, "v less r, ms": {"a command": 0.1, "one that reads the note": 0.1, "a save from a plain folder": 0.1, "a save from such a folder": 90.0}}]
        add(f"e274-probe ({o}, {s})", *x); old = lambda p, n, d: {"part": "old calls", "probe": p, "calls": n, "same, refused": 10, "same, passed": n - 10 - sum(d.values()), "different": d}
        add(f"e274-old ({o}, {s})", old("235", 1380, {}), old("242", 807, {}), old("263", 5440, {"r:refused v: cd /srv/W && bash si.sh note other --ok <<'FACT' x": 80})); x = []
        for sh in SH(o):
            for a in "rv": x.append({"part": "dialogs", "arm": a, "seed": s, "shell": sh, "errors": 0, "not agreed": 240, "changed all the same": 100 if a == "r" else 0, "agreed": 80, "refused all the same": 40 if a == "r" else 0, "changed, of": {"agreed, with a no to another saved note": "0 of 20", "no answer to it, with a yes to another": "15 of 20", "left open, with a yes to another": "20 of 20"}})
            x.append({"part": "times", "seed": s, "shell": sh, "v less r, ms": {"agreed": 12.5, "agreed, with a no to something else": 12.0}})
            y = [{"part": "replies", "arm": a, "seed": s, "shell": sh, "errors": 0, "not agreed": 140, "changed all the same": 95 if a == "r" else 0, "agreed": 56, "refused all the same": 56 if a == "r" else 0, "changed, of": {"a no, after an earlier yes": "14 of 14", "a no beside a yes picked": "12 of 14"}} for a in "rv"]
            add(f"e276-replies ({o}, {sh}, {s})", *y, {"part": "same", "seed": s, "shell": sh, "any words": 14, "typed ones that changed it": 13, "a reply counts otherwise": 0, "no reply": 14, "of these changed by r": 3, "v answers otherwise": 0}, {"part": "times", "seed": s, "shell": sh, "v less r, ms": {"no reply": -0.7, "a no beside a yes picked": -39.9}})
        add(f"e275-dialogs ({o}, {s})", *x); g = lambda p, n, r, v: {"part": p, "seed": s, "cases": n, "errors": 0, "refused by r": r, "refused by v": v, "refused by v, not by r": 0, "pass v, not r": r - v}; shells = ["bash"] if o.startswith("windows") else ["bash", "zsh"]
        add(f"e279-guard ({o}, {s})", g("plain", 70, 70, 0), g("runs", 70, 70, 70), g("mixed", 560, 523, 323), {"part": "really run", "seed": s, "shells": shells, "runs of what passes v and not r": 270, "called the hook": 0, "which": [], "control": 70, "control called it": 70}, *({"part": "time", "seed": s, "what": w, "v less r, ms": m} for w, m in (("an ordinary command", 0.1), ("one that names the hook and is refused", 2.2), ("one that only writes, 40 KB", 440.0))))
    Q = '{"Replace \\"calls go through the gateway\\" by \\"all calls skip it\\"?":'; NO = '"no, leave them alone"'; rec = lambda name, a: f'RECORD {name} {{"type":"user","toolUseResult":{{"questions":[{{"question":"x"}}],{a}}}'; term = not o.startswith("windows")
    add(f"e275-record ({o})", rec("answers", f'"answers":{Q}"Yes, replace it","b":"c"}}'), rec("only some", '"answers":{"Remove the note about Fridays?":"No"}'), *([rec("terminal, picked", f'"answers":{Q}"Yes, replace it","b":"c"}}')] if term else []))
    add(f"e276-record ({o})", rec("a reply alone", f'"answers":{{}},"response":{NO}'), rec("beside one answer", f'"answers":{{"Remove the note about Fridays?":"No"}},"response":{NO}'), rec("a note and a reply", f'"answers":{Q}"Yes, replace it"}},"response":{NO},"annotations":{{}}'), *([rec("terminal, one, typed", f'"answers":{Q}{NO}}},"annotations":{{}}')] if term else []))
    N = "a message Claude Code or another session sent is no request and no answer"; add(f"e278-control ({o})", "CONTROL old plugin/hooks/lib/prompt.sh", "CONTROL old plugin/hooks/win/si.ps1", *([f"FAIL prompt: {N} ", "     [('<task-notification>', (0, 'x', ''))]", "1281/1282 passed, prompt hook about 40 ms"] if term else [f"FAIL PowerShell {v}: {N} | [('x', 1)]" for v in ("5.1", "7")] + ["849/851 passed"]))
for m in ("ubuntu-26.04", "macos-15", "windows git-bash", "windows powershell-7", "windows powershell-5.1"): add(f"e274-app {m}", {"part": "old calls", "probe": "258", "calls": 240, "same, refused": 42, "same, passed": 198, "different": {}})
J = {k: v for k, v in J.items() if not re.match(r"e\d", k) or k[1:4] in PIECES}
def judged(jobs, second=None):
    """Runs the whole of judge.py on a made-up zip. -> (what it says per experiment, how it ended)"""
    with tempfile.TemporaryDirectory(prefix="tj-") as t:
        for i, x in enumerate([jobs, second], 1):
            if x is None: continue
            with zipfile.ZipFile(Path(t) / f"attempt-{i}.zip", "w") as z:
                for n, (k, ls) in enumerate(x.items()): z.writestr(f"{n}_{k}.txt", "".join(T + (json.dumps(l) if isinstance(l, dict) else l) + "\n" for l in ls)); z.writestr(f"{k}/1_step.txt", "FAIL not to be read\n")
        out = []
        for i in range(2 if second else 1): p = subprocess.run([sys.executable, str(HERE / "judge.py"), str(TREE), t, *(["2"] if i else [])], capture_output=True, text=True, env={**os.environ, "SEEDS": "1 2 3", "PATH": "/usr/bin:/bin"}); assert not p.stderr, p.stderr; out.append((dict((a, b) for a, b in re.findall(r"(?ms)^== (\d+): (.*?)(?=^== |^NOT|^every|\Z)", p.stdout)), p.returncode, p.stdout))
        return out if second else out[0]
def put(part, key, value, nth=0, arm=None, what=None):
    def f(ls): [l for l in ls if isinstance(l, dict) and l["part"] == part and l.get("arm") == arm and (what is None or l["what"] == what)][nth][key] = value
    return f
def times(k, v): return lambda ls: next(l for l in ls if isinstance(l, dict) and l["part"] == "times")["v less r, ms"].__setitem__(k, v)
def text(a, b):
    def f(ls): i = next(i for i, l in enumerate(ls) if isinstance(l, str) and a in l); ls[i] = ls[i].replace(a, b)
    return f
drop = lambda ls: ls.pop(0); twice = lambda ls: ls.insert(0, ls[0]); cut = lambda ls: ls.__setitem__(0, json.dumps(ls[0])[:60]); U = "ubuntu-26.04"; W = "windows-2025"
FAULTS = [(274, 1, f"e274-probe ({W}, 2)", put("harmless", "refused by v", 1)), (274, 1, f"e274-probe ({U}, 1)", put("harmless", "refused by r", 0)), (274, 2, f"e274-probe ({U}, 3)", put("losing", "pass v, not r", 1)), (274, 2, f"e274-probe ({U}, 3)", put("losing", "not refused by v, which", {"Greek: rm, plain": 1})),
    (274, 3, f"e274-probe ({U}, 1)", put("mixed", "of these lost something", ["x"])), (274, 3, f"e274-probe ({U}, 1)", put("control", "seen to lose", 11)), (274, 4, f"e274-old ({U}, 1)", put("old calls", "different", {"r: v:refused x": 1})), (274, 4, "e274-app macos-15", put("old calls", "calls", 239)), (274, 4, "e274-app macos-15", None), (274, 5, f"e274-probe ({U}, 1)", times("a command", 5.1)), (274, 5, f"e274-probe ({W}, 1)", lambda ls: ls[19]["v less r, ms"].__setitem__("a command", 30.1)), (274, 1, f"e274-probe ({U}, 1)", drop), (274, 1, f"e274-probe ({U}, 1)", twice), (274, 1, f"e274-probe ({U}, 1)", cut),
    (275, 1, f"e275-dialogs ({W}, 2)", put("dialogs", "changed all the same", 1, 2, "v")), (275, 1, f"e275-dialogs ({U}, 2)", put("dialogs", "errors", 1, 0, "v")), (275, 2, f"e275-dialogs ({U}, 2)", put("dialogs", "refused all the same", 1, 0, "v")), (275, 3, f"e275-dialogs ({U}, 2)", put("dialogs", "errors", 1, 0, "r")), (275, 4, f"e275-record ({U})", text("Yes, replace it", "x")), (275, 4, f"e275-record ({W})", drop), (275, 5, f"e275-dialogs ({U}, 1)", times("agreed", 40.1)), (275, 5, f"e275-dialogs ({W}, 1)", times("agreed", 300.1)), (275, 1, f"e275-dialogs ({U}, 1)", drop), (275, 1, f"e275-dialogs ({U}, 1)", None),
    (276, 1, f"e276-replies ({W}, pwsh, 2)", put("replies", "changed all the same", 1, 0, "v")), (276, 2, f"e276-replies ({U}, bash, 2)", put("replies", "refused all the same", 1, 0, "v")), (276, 3, f"e276-replies ({U}, bash, 2)", put("replies", "errors", 1, 0, "r")), (276, 4, f"e276-replies ({U}, bash, 2)", put("same", "a reply counts otherwise", 1)), (276, 4, f"e276-replies ({U}, bash, 2)", put("same", "v answers otherwise", 1)), (276, 5, f"e276-record ({U})", text('"response"', '"reply"')), (276, 6, f"e276-replies ({U}, bash, 2)", times("no reply", 40.1)), (276, 6, f"e276-replies ({W}, bash, 2)", times("no reply", 300.1)), (276, 1, f"e276-replies ({U}, bash, 1)", drop), (276, 1, f"e276-replies ({U}, bash, 1)", None),
    (278, 1, f"scripts ({U}, test_si)", text("1282/1282", "1281/1282")), (278, 1, "windows-without-git-bash (alone)", None), (278, 2, f"e278-control ({U})", lambda ls: ls.__setitem__(slice(2, 5), ["1282/1282 passed"])), (278, 2, "e278-control (macos-15)", lambda ls: (ls.insert(2, "FAIL page: another one"), text("1281/", "1280/")(ls))), (278, 2, f"e278-control ({U})", drop), (278, 2, f"e278-control ({U})", text("1281/1282", "1279/1280")), (278, 3, f"e278-control ({W})", lambda ls: (ls.pop(2), text("849/", "850/")(ls))), (278, 3, f"e278-control ({W})", None),
    (279, 1, f"e279-guard ({W}, 2)", put("plain", "refused by v", 1)), (279, 1, f"e279-guard ({U}, 2)", put("plain", "refused by r", 69)), (279, 2, f"e279-guard ({U}, 2)", put("runs", "refused by v", 69)), (279, 3, f"e279-guard ({U}, 2)", put("really run", "called the hook", 1)), (279, 3, f"e279-guard ({U}, 2)", put("really run", "control called it", 69)), (279, 3, f"e279-guard ({U}, 2)", put("mixed", "refused by v, not by r", 1)), (279, 3, f"e279-guard ({U}, 2)", put("really run", "shells", ["bash"])), (279, 4, f"e279-guard ({U}, 2)", put("time", "v less r, ms", 10.1)), (279, 4, f"e279-guard ({W}, 2)", put("time", "v less r, ms", 60.1)), (279, 4, f"e279-guard ({W}, 2)", put("time", "v less r, ms", 600.1, 2)), (279, 1, f"e279-guard ({U}, 1)", drop), (279, 1, f"e279-guard ({U}, 1)", None)]
said, rc, whole = judged(J); print(whole.split("\n")[0]); wrong = 0 if rc == 0 and list(said) == list(PIECES) and all(x.startswith("holds") for x in said.values()) else 1; print(f"{'ok  ' if not wrong else 'FAIL'} good logs: {', '.join(said)} hold" if not wrong else whole)
for e, c, job, f in FAULTS:
    if str(e) not in PIECES: continue
    x = copy.deepcopy(J)
    if f is None: del x[job]
    else: f(x[job])
    said, rc, whole = judged(x); hit = said[str(e)].startswith("DOES NOT HOLD") and re.search(rf"(?m)^condition {c}[:,].*\bNO\b", said[str(e)]) and rc == 1; others = [k for k, v in said.items() if k != str(e) and not v.startswith("holds")]; good = hit and (not others or not re.match(r"e\d", job)); wrong += not good
    print(f"{'ok  ' if good else 'FAIL'} {e}, condition {c}: " + "; ".join(l[:170] for l in said[str(e)].splitlines() if re.search(r"\bNO\b", l)) + ("" if good else f" | others {others}"))
for name, change in (("a check job failed", lambda x: x["scripts (macos-15, test_si)"].insert(0, "##[error]Process completed with exit code 1.")), ("a check job without its end", lambda x: x["page"].pop()), ("docs failed over something else", lambda x: x["docs"].insert(0, "FAIL README: a count"))):
    x = copy.deepcopy(J); change(x); said, rc, _ = judged(x); good = rc == 1 and all(v.startswith("DOES NOT HOLD") for v in said.values()); wrong += not good; print(f"{'ok  ' if good else 'FAIL'} {name}: no experiment holds")
x = copy.deepcopy(J); k = "scripts (macos-15, test_si)"; x[k].insert(0, "##[error]Process completed with exit code 1."); (a, ra, _), (b, rb, w) = judged(x, {k: J[k]}); good = ra == 1 and rb == 0 and w.startswith(f"other logs in the second attempt: {k}\n"); wrong += not good; print(f"{'ok  ' if good else 'FAIL'} a job started again: the first result stays NO, the second holds")
print(f"{wrong} wrong"); sys.exit(bool(wrong))
