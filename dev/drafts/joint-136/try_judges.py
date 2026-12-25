"""Tries judge.py, with the judges behind it, on the logs of a rehearsal: python3 dev/drafts/joint-136/try_judges.py <folder of count.py> <the folder judge.py filled>
What does not hold in the rehearsal itself is said first and expected all along; a fault planted for such an experiment shows nothing. Then one fault at a time goes in, and exactly the experiments it belongs to have to say NO as well. Nothing is fetched and no run is started."""
import json, re, subprocess, sys, tempfile, zipfile
from pathlib import Path
TREE, REAL = Path(sys.argv[1]).resolve(), Path(sys.argv[2]).resolve(); JUDGE = Path(__file__).with_name("judge.py"); PIECES = json.loads((TREE / "dev/drafts/joint-136/pieces.json").read_text())["pieces"]; ALL = set(PIECES)
with zipfile.ZipFile(REAL / "attempt-1.zip") as z: LOGS = {re.sub(r"^-?\d+_", "", n)[:-4]: z.read(n).decode("utf-8", "replace") for n in z.namelist() if "/" not in n and n.endswith(".txt")}
JOBS = json.loads((REAL / "jobs-1.json").read_text(encoding="utf-8"))
def put(folder, i, logs, ends):
    with zipfile.ZipFile(folder / f"attempt-{i}.zip", "w") as z:
        for n, (k, t) in enumerate(logs.items()): z.writestr(f"{n}_{k}.txt", t); z.writestr(f"{k}/1_step.txt", "FAIL not to be read\n")
    (folder / f"jobs-{i}.json").write_text(json.dumps({"jobs": [{**j, "conclusion": ends.get(j["name"], j["conclusion"])} for j in JOBS["jobs"]]}), encoding="utf-8")
def judged(first, second=None):
    """-> which experiments do not hold, how judge.py ended, what it said"""
    with tempfile.TemporaryDirectory(prefix="tj-") as t:
        put(Path(t), 1, *first)
        if second: put(Path(t), 2, *second)
        p = subprocess.run([sys.executable, str(JUDGE), str(TREE), t, *(["2"] if second else [])], capture_output=True, text=True); return set(re.findall(r"(?m)^== (\d+), .*: DOES NOT HOLD$", p.stdout)), p.returncode, p.stdout + p.stderr
def line(job, part, change, **want):
    """Changes one line of a probe in the log of one job."""
    def f(logs, ends):
        out = []; hit = 0
        for l in logs[job].splitlines(True):
            if '{"part"' in l or '{"arm"' in l or '{"probe"' in l:
                i = l.index(next(k for k in ('{"part"', '{"arm"', '{"probe"') if k in l)); d = json.loads(l[i:])
                if d.get("part") == part and all(d.get(k) == v for k, v in want.items()) and not hit: hit = 1; change(d); l = l[:i] + json.dumps(d) + "\n"
            out.append(l)
        assert hit, (job, part); logs[job] = "".join(out)
    return f
def text(job, f, end=None):
    def g(logs, ends): logs[job] = f(logs[job]); ends.update({job: end} if end else {})
    return g
def seed(e): return PIECES[e]["seeds"].split()[0]
TIMEOUT = "2026-01-01T00:00:00.0Z FAIL the page of many notes is built in time\n2026-01-01T00:00:00.0Z ##[error]Process completed with exit code 1.\n"; CHECK = "scripts (macos-15, test_stale)"
FAULTS = [("a check fails", text(CHECK, lambda t: TIMEOUT + t, "failure"), ALL), ("a check has no log", lambda l, e: l.pop(CHECK), ALL), ("a check's log is cut", text(CHECK, lambda t: t.replace("Cleaning up orphan processes", "")), ALL), ("docs fails over something else", text("docs", lambda t: "2026-01-01T00:00:00.0Z FAIL README: a link\n" + t), ALL)]
if "287" in PIECES:
    j = f"e287 (ps, windows-2025, {seed('287')})"
    FAULTS += [("287: another output", line(j, "the same", lambda d: d.update({"same output": d["events"] - 1}), shell="7"), {"287"}), ("287: a fifth file differs", line(j, "files", lambda d: d["differ"].append("hooks/si.sh")), {"287"}), ("287: a job is red that the checks do not know", lambda l, e: e.update({j: "failure"}), {"287"})]
if "288" in PIECES:
    j = f"e288-words (macos-15, bash, {seed('288')})"
    FAULTS += [("288: v changes a line", line(j, "words", lambda d: d.update({"changed all the same": 1}), arm="v"), {"288"}), ("288: a line of the probe is gone", text(j, lambda t: re.sub(r'(?m)^.*\{"part": "times".*\n', "", t)), {"288"}), ("288: the app writes another form", text("e288-record (windows-2025)", lambda t: t.replace("holdsPersonsWords", "holdsWords")), {"288"})]
if "289" in PIECES:
    j = f"e289-lock (windows-2025, powershell, {seed('289')})"
    FAULTS += [("289: v refuses an agreed one", line(j, "lock", lambda d: d.update({"refused all the same": 1}), arm="v"), {"289"}), ("289: slow", line(j, "times", lambda d: d["v less r, ms"].update({k: 301 for k in d["v less r, ms"]})), {"289"}), ("289: another seed", text(j, lambda t: t.replace(f'"seed": {seed("289")}', '"seed": 4')), {"289"})]
if "290" in PIECES:
    j = f"e290 (macos-15, {seed('290')})"
    FAULTS += [("290: values in brackets go through", line(j, "round", lambda d: d.update(stopped=0), arm="v"), {"290"}), ("290: the words of the count", text(j, lambda t: t.replace('"set": "trial"', '"set": "counted"')), {"290"})]
if "291" in PIECES:
    j = "silent-guard windows powershell-5.1"; s = int(seed("291"))
    FAULTS += [("291: a third file differs", line(j, "files", lambda d: d["changed"].append("hooks/si.sh")), {"291"}), ("291: the guard is slow", text(j, lambda t: re.sub(r'(\{"part": "ordinary".*?"v": \{"edits": \d+, "ms": )[\d.]+', r"\g<1>9999", t)), {"291"})]
if "292" in PIECES:
    s = seed("292")
    FAULTS += [("292: another answer to a long request", line(f"e292-same (linux, {s})", "same answers", lambda d: d.update(same=119)), {"292"}), ("292: a key is written", line(f"e292-folder (no, {s})", "writes", lambda d: d.update(stopped=13), arm="PowerShell 7, v"), {"292"})]
if "293" in PIECES:
    j = f"e293 (windows-2025, {seed('293')})"; c = "e293-creddata (held)"
    FAULTS += [("293: secrets behind a path go through", line(j, "behind a path", lambda d: d["refused"].update(v=0), engine="pwsh"), {"293"}), ("293: something r stops passes v", line(j, "older secrets", lambda d: d["refused"].update({"only r": 1}), engine="bash"), {"293"}),
               ("293: an id is refused", line(j, "an id", lambda d: d["refused"].update({"only v": 1}), engine="powershell"), {"293"}), ("293: CredData is not there", lambda l, e: l.pop(c), {"293"}), ("293: another new false alarm", text(c, lambda t: t.replace("DONE held", "DIFFERS v refuses F data/0/a.json 1\nDONE held")), {"293"}),
               ("293: the control is gone", text(j, lambda t: re.sub(r'(?m)^.*\{"part": "control".*\n', "", t)), {"293"}), ("293: the words of the count", text(j, lambda t: t.replace('"set": "trial"', '"set": "counted"')), {"293"})]
if "290" in PIECES:
    j = f"e290-long (windows-2025, {seed('290')})"
    FAULTS += [("290: a long log is refused", line(j, "long", lambda d: d.update({"said v": ["allowed", "late"], "said r": ["allowed"]}), engine="pwsh"), {"290"}), ("290: a long log takes too long", line(j, "long", lambda d: d.update({"v / r": 2.61}), engine="bash"), {"290"}), ("290: something 0.2.135 stops gets through", line(j, "lines", lambda d: d.update({"only r": 1}), engine="powershell"), {"290"}), ("290: no times", lambda l, e: l.pop(j), {"290"})]
if "292" in PIECES:
    j = "e292-planted (2.1.138)"; FAULTS += [("292: a planted program is started", text(j, lambda t: re.sub(r"(\d+)/(\d+) passed", "1/2 passed", t)), {"292"}), ("292: an older app is not there", lambda l, e: l.pop(j), {"292"})]
if "294" in PIECES:
    s = seed("294"); j = f"e294-read (windows-2025, bash, {s})"
    FAULTS += [("294: a line changes after a no", line(j, "lock", lambda d: d.update({"changed all the same": 1}), arm="v"), {"294"}), ("294: an agreed change is refused", line(f"e294-read (macos-15, bash, {s})", "lock", lambda d: d.update({"refused all the same": 1}), arm="v"), {"294"}),
               ("294: an ordinary message is judged otherwise", line(f"e294-read (windows-2025, pwsh, {s})", "same", lambda d: d.update({"v answers otherwise": 1})), {"294"}), ("294: slow", line(f"e294-read (ubuntu-26.04, bash, {s})", "times", lambda d: d["v less r, ms"].update({k: 41 for k in d["v less r, ms"]})), {"294"}), ("294: a job is not there", lambda l, e: l.pop(f"e294-read (windows-2025, powershell, {seed('294')})"), {"294"})]
if "298" in PIECES:
    j = f"e298 (windows-2025, {seed('298')})"
    FAULTS += [("298: a copy is made", line(j, None, lambda d: d.update(copies=1), group="never", arm="v"), {"298"}), ("298: a skill is not tried", line(j, None, lambda d: d.update(tried=False), group="may", arm="v"), {"298"}), ("298: a job is not there", lambda l, e: l.pop(j), {"298"})]
def with_(f): l, e = dict(LOGS), {}; f(l, e); return l, e
BASE = judged((dict(LOGS), {}))[0]; print(f"does not hold in the rehearsal itself: {', '.join(sorted(BASE)) or 'none'}")
got = [("as it is", judged((dict(LOGS), {})), set(), 0), *[(n, judged(with_(f)), want, 1) for n, f, want in FAULTS]]
failed = with_(FAULTS[0][1]); own = next(j for j in LOGS if re.match(r"silent-guard |e\d", j))
got += [("second attempt, the check passes", judged(failed, (dict(LOGS), {})), set(), 0), ("second attempt, it fails again", judged(failed, failed), ALL, 1), ("second attempt, an experiment's own job ran again", judged(failed, with_(text(own, lambda t: t + "again\n"))), set(), 1)]
wrong = [(n, f"wanted NO for {sorted(want) or 'none'} and {end}, got {sorted(no)} and {rc}", said[-600:]) for n, (no, rc, said), want, end in got for want, end in [(set(), 1) if "own job" in n else (want | BASE, int(bool(end or BASE)))] if (no, rc) != (want, end)]
for x in wrong: print("WRONG", *x)
print(f"{len(got) - len(wrong)}/{len(got)} as they should be"); sys.exit(bool(wrong))
