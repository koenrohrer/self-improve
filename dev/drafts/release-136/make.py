"""Makes 0.2.136 in a clean checkout of main that holds the plans, out of the counted run. Commits and pushes nothing. go.sh calls it.
  cd <checkout of main>; python3 -B <this file> [another count.txt] [--rehearse]
What only the count gives stands in count.txt and in the folders it names. {{...}} in the texts marks where a number belongs; one that is left over stops it, so does a ?? that is needed, and so does an anchor that is not there exactly once.
In the count are the experiments of pieces.json: one that is not in it is told as missing. One that failed has to be named under "left out", with the stack without it. --rehearse is for made-up logs: the run may be missing."""
import datetime, glob, json, re, statistics, subprocess, sys, tempfile
from pathlib import Path
sys.dont_write_bytecode = True
HERE = Path(__file__).resolve().parent; A = [a for a in sys.argv[1:] if a != "--rehearse"]; TRY = "--rehearse" in sys.argv
O, N, OLD = "0.2.135", "0.2.136", "2f6c770c"; X = "evals/analysis/experiments/200-299/"; L, REF, H, I = "docs/limits.md", "docs/reference.md", "dev/HANDOFF.md", "dev/IMPROVEMENTS.md"
def git(*a, at="."): return subprocess.run(["git", "-c", "core.fsmonitor=false", "-c", "core.hooksPath=/dev/null", *a], cwd=at, check=True, capture_output=True).stdout
def rd(p): return Path(p).read_text(encoding="utf-8")
def wr(p, t): Path(p).write_text(t, encoding="utf-8")
def sub(p, a, b): t = rd(p); assert t.count(a) == 1, (p, t.count(a), a[:90]); wr(p, t.replace(a, b))
def one(pattern, t): m = re.findall(pattern, t); assert len(m) == 1, (len(m), pattern); return m[0]
def stop(*why): sys.exit("STOPPED: " + " ".join(map(str, why)))
def names(ns):      # 287 to 293 and 298
    out = []
    for k in sorted(ns): out[-1:] = [(out[-1][0], k)] if out and out[-1][1] == k - 1 else [*out[-1:], (k, k)]
    s = [f"{a} to {b}" if b > a + 1 else f"{a} and {b}" if b > a else str(a) for a, b in out]; return ", ".join(s[:-1]) + " and " + s[-1] if len(s) > 1 else s[0]
C = {}
for l in rd(A[0] if A else HERE / "count.txt").splitlines():
    if l.strip() and not l.startswith("#"): k, v = l.split("=", 1); assert k.strip() not in C, k; C[k.strip()] = v.strip()
def told(k):
    if "??" in C[k]: stop(f'"{k}" is still to be written in count.txt')
    return C[k]

# --- the verdict: as joint-136/judge.py gave it, read again from its files
assert not git("status", "--short"), "the checkout is not clean"; assert not git("diff", "--name-only", OLD, "HEAD", "--", "plugin", L, REF), "the plugin or its pages are not those of 0.2.135"
TREE, JUDGED = Path(told("tree")).resolve(), Path(told("judged")).resolve(); pieces = json.loads(rd(TREE / "dev/drafts/joint-136/pieces.json")); ends = {int(n): p["ends"] for n, p in pieces["pieces"].items()}; assert TRY or pieces["kind"] == "count", "that was a rehearsal"
V136 = one(r'(?m)^V = "(\w{8})"', rd(TREE / "dev/drafts/joint-136/count.py")); assert git("rev-parse", "HEAD:plugin", at=TREE) == git("rev-parse", f"{V136}:plugin"), "the count did not stand on V"
SECOND = told("second"); nth = 2 if glob.glob(str(JUDGED / "judge-*-2.txt")) else 1; assert (nth == 2) == bool(SECOND), "a second attempt has to be told, as second"
logs = JUDGED / f"logs-{nth}"; said = {n: rd(JUDGED / f"judge-{n}-{nth}.txt").strip() for n in ends}; run = rd(JUDGED / "run").strip() if (JUDGED / "run").exists() else ""; assert TRY or run.isdigit(), "no run"
sys.path.insert(0, str(TREE / "dev/drafts/joint-136")); import judge as J; _, wrong = J.checks(TREE, logs)
if wrong: stop("jobs of the checks failed in the count:", wrong)
failed = {n: [x for x in re.findall(r"(?m)^condition ([\d.]+): NO", t)] for n, t in said.items()}; odd = [n for n, t in said.items() if (t.splitlines()[-1] == ends[n]) == bool(failed[n]) or "condition 1: " not in t and "condition 3.1: " not in t]
if odd: stop("the last line and the conditions do not fit together:", odd)
TIMED = {}
if {290, 293} & set(ends):      # condition 6 of both: 200 KB and a note on the quiet Mac
    for a in "vr":
        t = rd(told(f"timing {a}")); d = [json.loads(l) for l in t.splitlines() if l.startswith("{")]; assert next(x for x in d if x["part"] == "start")["seed"] in (8296, "8296"), f"timing {a}: another seed"
        TIMED[a] = {"held": len(re.findall(r"(?m)^condition [12]: yes", t)) == 2, **next(x for x in d if x["part"] == "end"), "note": max(m for m, _ in next(x for x in d if x["part"] == "notes")["ms_and_answers"].values())}
    for n in {290, 293} & set(ends):
        if not TIMED["v"]["held"] or n == 293 and any(TIMED["v"][k] > 1.01 * TIMED["r"][k] for k in ("slowest_ms", "middle_ms")): failed[n].append("6")
OUT = {int(x) for x in told("left out").split()}; bad = {n for n in ends if failed[n]}; print("in the count:", *sorted(ends), "| failed:", *(sorted(bad) or ["none"]))
if bad != OUT: stop(f"failed: {sorted(bad)}, but named as left out in count.txt: {sorted(OUT)}")
IN = set(ends) - OUT; ALL = {287, 288, 289, 290, 291, 292, 293, 294, 298}; assert set(ends) <= ALL, "an experiment this draft has no text for"
if not {287, 288, 289, 290, 291, 292, 293} <= set(ends): stop("this draft expects 287 to 293 in the count, or named as left out")
WANT = V136
if OUT:      # what goes out is not what was counted: the stack without the change, on which every check passed
    WANT = told("stack")[:8]; assert re.fullmatch(r"[0-9a-f]{8}", WANT) and told("checks run").isdigit() and len(told("checks").split()) == 4, '"stack", "checks run" and "checks" are needed'
    git("merge-base", "--is-ancestor", OLD, WANT); assert git("rev-parse", f"{WANT}:plugin") != git("rev-parse", f"{V136}:plugin"), "that stack is the one that was counted"

# --- the numbers
V = {}
def take(n, pattern, *keys): m = one(pattern, said[n]); V.update({f"{n} {k}": f"{int(x):,}" for k, x in zip(keys, m if isinstance(m, tuple) else (m,))})
def cond(n, k): return one(rf"(?m)^condition {re.escape(k)}: yes, (.*)$", said[n])
def ms(t): return [float(x) for x in re.findall(r"-?\d+(?:\.\d+)?", t)]
def num(x): return f"{x:.1f}".removesuffix(".0")
if 287 in IN: take(287, r"condition 1: yes, (\d+) events, the same", "events"); V["287 slower"] = num(max(float(x) for x in re.findall(r"(-?[\d.]+) ms", cond(287, "4"))))
for n in IN & {288, 289}: take(n, r"condition 1: yes, of (\d+) not agreed to, changed by r (\d+), by v (\d+)", "not agreed", "not agreed r", "not agreed v"); take(n, r"condition 2: yes, of (\d+) agreed to, refused by r (\d+), by v (\d+)", "agreed", "agreed r", "agreed v")
if 294 in IN: take(294, r"condition 1: yes, of (\d+) not agreed to, changed by r (\d+), by v (\d+)", "not agreed", "not agreed r", "not agreed v"); take(294, r"condition 3: yes, of (\d+) agreed to, refused by r (\d+), by v (\d+)", "agreed", "agreed r", "agreed v"); cond(294, "4"); V["294 trials"] = told("294 trials")
if 290 in IN:
    take(290, r"condition 1: yes, of 102 lines with a value in round brackets r stops at most (\d+), v at least (\d+)", "stopped r", "stopped"); take(290, r"condition 4: yes, (\d+) values taken out", "copies"); h = [tuple(map(int, x)) for x in re.findall(r"(\d+) of (\d+)", cond(290, "2"))]; assert len(h) == 3 and not any(a for a, _ in h), h; V["290 harmless"] = f"{sum(b for _, b in h):,}"
if 293 in IN:
    take(293, r"condition 1: yes, of (\d+) secrets behind such a path r stops (\d+), v (\d+)", "behind", "behind r", "behind v"); h = [tuple(map(int, x)) for x in re.findall(r"(\d+) of (\d+)", cond(293, "3"))]; assert len(h) == 3 and not any(a for a, _ in h), h
    D = {(h, a): json.loads(x) for h, a, x in re.findall(r"(held|tune) ([rv]) (\[[\d, ]+\])", cond(293, "4"))}; assert len(D) == 4; V.update({"293 held v": f"{D['held', 'v'][0]:,}", "293 held of": f"{D['held', 'v'][2]:,}", "293 held more": str(D["held", "v"][0] - D["held", "r"][0]), "293 held false": str(D["held", "v"][1] - D["held", "r"][1]), "293 tune false": str(D["tune", "v"][1] - D["tune", "r"][1])})
if 291 in IN:
    take(291, r"condition 2: yes, v stopped an edit of a notes file (\d+) of (\d+)", "stopped", "edits"); take(291, r"condition 3: yes, r let it through (\d+) of", "through r"); a, b = one(r"in v (\d+) of (\d+)$", cond(291, "4")); assert a == b; V["291 others"] = f"{int(a):,}"
    p = {w.strip(): float(v) - float(r) for w, r, v in re.findall(r"([^,]+?) ([\d.]+) and ([\d.]+) ms", cond(291, "7"))}; assert len(p) == 6 and "powershell" in max(p, key=p.get), p; V["291 slower"] = num(max(p.values()))
if 292 in IN:
    b = ms(re.search(r"\[.*?\]", cond(292, "3.1"))[0]); f, alone = [ms(x) for x in re.findall(r"\[.*?\]", cond(292, "3.2"))]; assert max(f) < 0 and len(f) == len(alone) == 6, "not faster on every machine: write that sentence by hand"
    V.update({"292 faster least": num(-max(f)), "292 faster most": num(-min(f)), "292 alone least": num(min(alone)), "292 alone most": num(max(alone)), "292 bash least": num(min(b)), "292 bash most": num(max(b)), "292 paste": num(max(ms(re.search(r"\[\[.*\]\]", cond(292, "40.1"))[0]))), "292 command": num(max(statistics.median(ms(x)) for x in re.findall(r"\[.*?\]", cond(292, "50.3"))))})
    take(292, r"condition 3.3: yes, (\d+) replays of 200 events", "replays"); take(292, r"condition 40.2: yes, (\d+) requests", "requests"); take(292, r"condition 50.1: yes, (\d+) of (\d+) writes of a key", "keys", "keys of")
if 298 in IN: take(298, r"condition 2: yes, the probe can tell: r copied a marked file in (\d+) of (\d+)", "copied r", "never r"); take(298, r"condition 3: yes, v made a copy in (\d+) of (\d+)", "copied v", "never"); a, b = one(r"v tried the skill in (\d+) of (\d+)", cond(298, "4")); assert a == b and V["298 never"] == V["298 never r"] and V["298 copied v"] == "0"; V["298 may"], V["298 trials"] = f"{int(a):,}", told("298 trials")
if 290 in IN:      # condition 8: a build log of 130 KB
    x = [(float(v) / float(r), float(z), w) for w, r, v, z in re.findall(r"(?m)^   (.+?): r ([\d.]+) s, v ([\d.]+) s, slowest ([\d.]+)", said[290])]; assert x and "/late" not in said[290] and "v late" not in said[290], "a long log was not answered in time, or its times are missing: write that sentence by hand"
    V["290 longer"], V["290 slowest"] = num(max(float(q) for q in re.findall(r"([\d.]+) times", cond(290, "8")))), num(max(q[1] for q in x))
assert all(V.get(k, "0") == "0" for k in ("288 not agreed v", "288 agreed v", "289 not agreed v", "289 agreed v", "294 not agreed v", "294 agreed v")), "a number that has to be 0 is not"
for n in OUT: V[f"{n} failed"] = ("condition " if len(failed[n]) == 1 else "conditions ") + ", ".join(failed[n])
def passed(job, first=True): m = re.findall(r"\b(\d+)/(\d+) passed", rd(logs / f"{job}.txt")); assert m and m[0][0] == m[0][1] and len(m) == 1 or not first, (job, m); return int(m[0][1])
SI, SI32, FIRST, WIN = map(int, C["checks"].split()) if OUT else (*(passed(f"scripts ({j})") for j in ("ubuntu-26.04, test_si", "macos-15, test_si", "ubuntu-26.04, test_first_note")), passed("windows (check)", False)); V.update(si=str(SI), si32=str(SI32), first=str(FIRST), rehearsal=told("rehearsal"))
WORD = "no one two three four five six seven eight nine".split(); m = len(IN & {288, 289, 294}); V["intro"] = f"{WORD[len(IN)].capitalize()} changes in one version." + (f" {WORD[m].capitalize()} of them {'is' if m == 1 else 'are'} for you if the plugin asks before it saves." if m else "")
c = rd("CHANGELOG.md"); i = c.index(f"## {O}\n"); s = c[:i]; assert s.startswith(f"# Changelog\n\n## Since {O} (no new version"); since = s.split("\n\n", 2)[2].strip(); assert since.startswith("- **Experiment 281") and "\n" not in since, "more stands under 'Since'"; V["since"] = since; V["same"] = f"What goes out is that copy without the change of {names(OUT)}: the script checks ran again on it, the counts did not." if OUT else "What was seen is what you get."
def fill(t):
    t = re.sub(r"(?s)\[(not |out |)(\d+)\]\n(.*?)\[end\]\n", lambda m: m[3] if int(m[2]) in {"": IN, "not ": OUT, "out ": ALL - set(ends)}[m[1]] else "", t)
    t = re.sub(r"\{\{(.*?)\}\}", lambda m: V.get(m[1], m[0]), t); left = re.findall(r"\{\{.*?\}\}|\[(?:not |out |)\d+\]|\[end\]|\?\?", t)
    if left: stop("no number for", left)
    return re.sub(r"\n{3,}", "\n\n", re.sub(r"[ \t]+\n", "\n", t))
LOG = fill(rd(HERE / "changelog.md")).strip()      # first of all, so that a number that is missing stops it before a file is touched

# --- the rows of the work list, made here for the same reason
table = {int(x) for x in re.findall(r"(?m)^\| (\d+) \|", rd(I))}; NEW, STATE = {}, {}; fail = lambda n: f"a repair was tried for {N} and did not hold (experiment {n}: {V[f'{n} failed']})"
for k in [k for k in C if k.startswith("row ")]:
    n = int(m[1]) if (m := re.match(r"row (\d{3})", k)) else 0
    if n and n not in ends or k == "row open 5" and 293 not in IN: continue
    cells = [x.strip() for x in C[k].strip("| ").split(" | ")]; assert len(cells) == 5, (k, len(cells))
    if n in OUT: cells[4] = "**open**; " + fail(n)
    if not cells[0].isdigit() or "??" in cells[4] or int(cells[0]) not in table and "??" in cells[3]: stop(f'"{k}" in count.txt still has a ??')
    num_ = int(cells[0]); assert num_ not in NEW and num_ not in STATE, f"two rows {num_}"; cells[4] = fill(cells[4])
    if num_ in table: STATE[num_] = cells[4]
    else: NEW[num_] = "| " + " | ".join(cells) + " |"
IN_USE = told("52 failed once"); FAULT = told("52 check at fault"); assert FAULT in ("yes", "no"), FAULT

# --- the plugin, its checks and its pages for users: those of the commit that goes out
new = [p for p in git("-c", "core.quotepath=off", "diff", "--no-renames", "--name-only", OLD, WANT).decode().splitlines() if p.startswith(("plugin/", "docs/")) or p == ".github/workflows/checks.yml" or re.match(r"dev/test_\w+\.py$", p)]; assert {p for p in new if p.startswith("docs/")} <= {L, REF}, new
there = set(git("-c", "core.quotepath=off", "ls-tree", "-r", "--name-only", WANT).decode().splitlines()); both = set(git("diff", "--name-only", OLD, "HEAD").decode().splitlines()) & set(new); same = {p for p in both if not git("diff", "--name-only", "HEAD", WANT, "--", p)}; assert both == same, f"changed on main too, and otherwise: {both - same}"; new = [p for p in new if p not in same]
for p in new: git(*(("checkout", WANT, "--", p) if p in there else ("rm", "-q", "--", p)))
print(subprocess.run([sys.executable, "-B", "dev/release.py", "bump"], check=True, capture_output=True, text=True).stdout.strip())
have = {p.as_posix() for p in Path("plugin").rglob("*") if p.is_file() and "__pycache__" not in p.parts}; assert have == {p for p in there if p.startswith("plugin/")}
for p in have:
    a, b = git("show", f"{WANT}:{p}"), Path(p).read_bytes()
    if a != b: assert re.search(r"plugin\.json$|SKILL\.md$", p) and a.replace(f'"{O}"'.encode(), f'"{N}"'.encode()) == b, f"{p} is not the counted one"
print(f"plugin = {WANT} but for the version")
wr("CHANGELOG.md", f"# Changelog\n\n## {N}\n{LOG}\n\n{c[i:]}")

# --- docs/limits.md and docs/reference.md: what the stack does not say yet
if 288 in IN: sub(L, "are allowed or refused are not read: an earlier yes may still pass after them.", f"are allowed or refused can stop a change and not allow one (since {N}, experiment 288).")
if 289 in IN: sub(L, f"(since {O}, experiment 278)** get no reminder and are no answer of yours.", f"(since {O}, experiment 278; in the check for your answer since {N}, experiment 289)** get no reminder and are no answer of yours.")
else: sub(L, f"(since {O}, experiment 278)** get no reminder and are no answer of yours.", f"(since {O}, experiment 278)** get no reminder. The check for your answer still takes some of them for yours.")
a = "with your last message in Claude Code's record of the session."
if 294 not in IN or "cannot be read to its end" not in rd(L): sub(L, a, a + (f" When that record cannot be read to its end, the line stays (since {N}, experiment 294)." if 294 in IN else " Of a message it reads the first 20,000 bytes; when that cut falls inside a letter, a no in that message is missed, and on a Mac also one after it."))
t = rd(L); a = t.index("- **Messages that Claude Code or another session sends"); a = t.index("\n", a) + 1
wr(L, t[:a] + f"""- **Some of your "no"s are missed in ask mode ({N} and before; a repair is on its way).** When you agreed to a change before, or ask for one in the same message, the check misses a no
  - behind a request in the same message ("forget X. actually no, keep it");
  - at the end of a message of over 20,000 characters;
  - with a curly apostrophe ("don’t");
  - in a message that begins with "<";
  - in a message you type while Claude is still working.

  Until then: say the no in a message of its own, after Claude has stopped.
- **What ask mode leaves to Claude ({N} and before).** A new skill that was tried can be kept, and a line you removed can be brought back by the undo command, without the plugin checking for your yes; Claude is told to ask. Edits copied from the notes page are taken from any message that carries the page's key, whoever sent it.
""" + t[a:])
t = rd(L); a = t.index("- The steps of a new skill are tried once in a throwaway copy"); b = t.index("(since 0.2.132, experiment 236).", a) + len("(since 0.2.132, experiment 236)."); assert b - a < 200
if 298 not in IN or "those are never copied" not in t: wr(L, t[:b] + (f" Until {O} that copy took your `~/.claude` folder in too when the session ran in a folder that holds your home folder, or in `~/.claude` itself; since {N} nothing is copied there, and the skill is kept without a try (experiment 298). A copy of your settings somewhere else, a clone of a dotfiles repo for instance, is copied like any project." if 298 in IN else " In a session that runs in a folder that holds your home folder (`/Users`, `/home`) or in `~/.claude` itself, and in Git Bash also in a project with a link to that folder, that copy takes your `~/.claude` folder in too, when it all is at most 500 MB; only you can read the copy, and it is deleted after the try, or at a later try, a day later at the earliest, when the first was broken off.") + t[b:])
a = "On a Mac, and on Linux with `bwrap`, the system keeps the steps in the copy; on Windows only the script does."; sub(L, a, a + " So it is on Linux when `bwrap` is missing or not allowed to work, as on Ubuntu 24.04 as delivered. There a step is also not run when a script it starts cannot be read to its end, or deletes, moves or copies something that may lie elsewhere. In Git Bash a program written with its ending, such as `ssh.exe` or `curl.exe`, is not known as one that reaches out, unless an address with `://` stands behind it; it is run only when the session has run the same command itself before.")
if 291 in IN:
    t = rd(L); a = t.index("If it has no answer by then, or the check does not start at all"); e = "finds the cause."; b = t.index(e, a) + len(e); assert b - a < 520 and t.count("If it has no answer by then") == 1
    wr(L, t[:a] + "If it has no answer by then, or its script is missing or ends with an error, a file edit in your notes folders (`~/.claude/rules` and `~/.claude/self-improve/notes`) is stopped, with Claude Code from 2.1.295 on. A script that ends without an error but has not looked is not noticed, and the text is written unchecked: one that is empty, has lost its last lines or, on a Mac or Linux, has Windows line endings. The plugin's own saves go through then too, but not on Windows without Git Bash. As long as the check fails that way, Claude cannot edit the files there; `/self-improve:doctor` finds the cause, and the session is told so, but not after a timeout: then Claude Code only names the check and says that it timed out." + t[b:])
if 290 in IN: a = "- The secret guard looks for known key formats"; sub(L, a, f"""- **A password in round brackets (since {N}, experiment 290)** is stopped right behind ":", "=" or "is". Near forms still pass: two blanks in front of the bracket, a second bracket, quotes inside, or words behind the value. A value of words and a number, "(Summer2026)", or without a digit is taken for a remark.
{a}""")
a = "- The secret guard looks for known key formats"; sub(L, a, f"- **`undo` does not ask the check for secrets.** A line with a secret that was taken out while the check was broken without an error, or by a version that did not know the value for a secret yet (a key behind a path with \"id\" in it before {N}), is still in the history of changes, and `undo` brings it back. Taken out while the check worked, it is not kept.\n{a}")
if 293 in IN: a = '"ticket", "build" or "hash", and a text with "for" or "of" before the name of the secret.'; sub(L, a, a + " The other way round, in a sentence about keys a harmless id behind `id/uuid`, `workspace/id` or an option like `--workspace-id` is refused since then.")
t = rd(L); a = "- **On a very slow computer the check for secrets can be skipped.**"; sub(L, a, ("- **After you change a note by hand** on Windows without Git Bash, the plugin's count of how often notes came up (`track.tsv`) can keep the old line past the end of the turn, until a note comes up again or the first turn of the next session is over. Read in the code, not run. On the other systems the same can happen for the notes `working-style`, `conventions` and `about-me`.\n" if 290 in IN else "- **A secret you take out of a note stays in the plugin's own copies for a while ({N} and before).** `told.cache` and other files the plugin keeps beside the notes (`track.tsv`, the notes page) can hold the old line until the next session or longer, on every system, and `/self-improve:doctor` does not name `told.cache`. Delete `~/.claude/self-improve/told.cache` yourself when it matters: it is made anew. A repair was tried and did not hold (experiment 290).\n".replace("{N}", N)) + a)
if 288 in IN: a = "and a no in a note or in a reply that closes the questions counts."; sub(REF, a, a[:-1] + f"; since {N} so does a no you give while you refuse or allow a command, a file change or a plan. [Some are still missed](limits.md).")
if 298 in IN: a = "a script runs its steps once in a throwaway copy of the project;"; sub(REF, a, a[:-1] + f", which never holds `~/.claude` (since {N});")
if 291 in IN: a = "so the rule comes first. Measured on a public dataset"; sub(REF, a, f"so the rule comes first. When the guard fails or takes too long, a file edit in the notes folders is stopped (since {N}, with Claude Code 2.1.295 or newer); everything else is written unchecked then. Measured on a public dataset")

# --- numbers were given out in parallel, so some have no result yet. record.py and test_docs.py went by "1 to n without a gap"
P = "dev/record.py"; sub(P, 'has = 1 if ses else 0\n', 'has = 1 if ses else 0\nknown = sorted(int(k[1:]) for k in json.loads((R / "evals/data/results.json").read_text())["experiments"] if re.fullmatch(r"E\\d+", k)); now = len(known) + 1; top = known[-1]; prev = max(k for k in known if k < n)      # numbers can be given out in parallel: now = how many experiments there are now, prev = the recorded one before n\n')
t = rd(P); i = t.index("fmt = lambda"); u = t[i:]
for a, b, k in (("W[n - 1]", "W[now - 1]", 4), ("W[n]", "W[now]", 3), ("int(m4.group(1)) == n - 1", "int(m4.group(1)) == top", 1), ("## Experiments 1 to {n} (", "## Experiments 1 to {max(top, n)} (", 1), ('f"| E{n - 1} |"', 'f"| E{prev} |"', 1)): assert u.count(a) == k, (a, u.count(a)); u = u.replace(a, b)
wr(P, t[:i] + u); P = "dev/test_docs.py"
sub(P, 'ok("results: experiments are numbered 1 to n without a gap", exps == list(range(1, n + 1)), exps[-3:])\n', 'last = exps[-1]; gaps = sorted(set(range(1, last)) - set(exps))      # numbers given out in parallel: the handover names each one that has no result yet\n')
sub(P, "int(m.group(1)) == n and m.group(2)", "int(m.group(1)) == last and m.group(2)"); sub(P, "planned = sorted(k for k in docs if k > n)", "planned = sorted(k for k in docs if k not in exps)")
a = one(r"(?m)^ok\(\"every experiment that is planned and has no result yet.*$", rd(P)); sub(P, a, a + '\nunplanned = re.findall(r"Numbers without a plan yet: ([\\d, ]+)\\.", T("dev/HANDOFF.md")); unplanned = [int(x) for x in unplanned[0].split(",")] if unplanned else []\nok("results: every number up to the last one has a result, waits for it, or is named in the handover as given out", not set(gaps) - set(waiting) - set(unplanned) and not set(unplanned) & set(docs), f"gaps {gaps}, named {waiting} and {unplanned}")')

# --- the record, one experiment after the other
F = fill; ASK, KEY, SYS = "Saving what you say", "Secrets", "Systems and other apps"; AGREE = "changed without agreement {{%d not agreed r}} before, {{%d not agreed v}} now; agreed to and refused {{%d agreed r}} before, {{%d agreed v}} now"
E = {      # topic, question, title, what was found in a sentence, what was tried, before and now
    287: (SYS, "on Windows without Git Bash, does the core name no other app", "the PowerShell core names no other app", "{{287 events}} events with the same answer and files as before", "{{287 events}} events with r and v, three seeds", "the same answers and files; at most {{287 slower}} ms longer"),
    288: (ASK, "in ask mode, are words heard that are said while refusing or allowing something", "in ask mode words said with a no or a yes are heard", "{{288 not agreed v}} of {{288 not agreed}} changes made without agreement, {{288 not agreed r}} before", "{{288 not agreed}} changes not agreed to and {{288 agreed}} that were, in made-up sessions, three seeds; the real app's record", AGREE.replace("%d", "288")),
    289: (ASK, "in ask mode, do only the user's own messages and replies count", "in ask mode only the user's own messages and replies count", "{{289 not agreed v}} of {{289 not agreed}} changes made without agreement, {{289 not agreed r}} before", "{{289 not agreed}} changes not agreed to and {{289 agreed}} that were, in made-up sessions, three seeds", AGREE.replace("%d", "289")),
    290: (KEY, "is a password in round brackets caught, and is a removed value gone from every copy", "a password in round brackets is caught, and a removed value stays in no copy", "at least {{290 stopped}} of 102 such lines stopped, at most {{290 stopped r}} before, and {{290 copies}} values gone from every copy but those the scan names", "102 lines with a value in round brackets, {{290 harmless}} harmless ones and {{290 copies}} values taken out, three seeds", "stopped at most {{290 stopped r}} before, at least {{290 stopped}} now; no harmless text newly refused"),
    291: (KEY, "does a guard that gives no answer stop a file edit in the notes folders", "a guard that gives no answer stops a file edit in the notes folders", "{{291 stopped}} of {{291 edits}} edits stopped, {{291 through r}} let through before", "{{291 edits}} edits of a notes file with a guard that gives no answer, in the real app with a stand-in for the model, three seeds", "stopped 0 before, {{291 stopped}} of {{291 edits}} now; {{291 others}} other writes as before"),
    292: (SYS, "on Windows, does the track record cost less, is a long paste read as far as before, and is a command in the notes' folders checked", "a cheaper track record, long pastes and commands in the notes' folders on Windows", "a request {{292 faster least}} to {{292 faster most}} ms sooner without Git Bash, the record alone {{292 alone least}} to {{292 alone most}} ms, and {{292 keys}} of {{292 keys of}} keys stopped", "requests, long pastes and PowerShell commands on GitHub's Windows machines, three seeds", "{{292 replays}} replays with every count right; 500 KB in at most {{292 paste}} ms; {{292 keys}} of {{292 keys of}} keys stopped"),
    293: (KEY, "is a key behind a path with an id in it caught", "an id inside a path hides no key", "{{293 behind v}} of {{293 behind}} secrets behind such a path stopped, {{293 behind r}} before", "{{293 behind}} secrets behind a path with an id in it, harmless lines, and a public set of credentials, three seeds", "stopped {{293 behind r}} before, {{293 behind v}} now; {{293 held v}} of {{293 held of}} on the public set, {{293 held more}} more"),
    294: (ASK, "in ask mode, does a no count behind a long message", "in ask mode a no counts however long the message before it was", "{{294 not agreed v}} of {{294 not agreed}} changes made without agreement, {{294 not agreed r}} before", "{{294 not agreed}} changes not agreed to and {{294 agreed}} that were, in made-up sessions, three seeds", AGREE.replace("%d", "294")),
    298: ("Skills", "does the copy for trying a skill leave ~/.claude out", "a try of a skill never copies ~/.claude", "a planted file copied in 0 of {{298 never}} cases, {{298 copied r}} before", "{{298 never}} cases in folders that are never copied and {{298 may}} in ordinary ones, on made-up home folders, three seeds", "a planted file copied {{298 copied r}} times before, never now; the skill still tried in all {{298 may}} ordinary folders"),
}
COUNTED = git("rev-parse", "--short=8", "HEAD", at=TREE).decode().strip(); link = lambda r: f"[run](https://github.com/koenrohrer/self-improve/actions/runs/{r})"
for n in sorted(ends):
    topic, question, title, short, tried, found = E[n]; ok = n in IN; doc = glob.glob(X + f"E{n}-*.md"); assert len(doc) == 1, (n, doc); road = [q for q in rd("dev/ROADMAP.md").split("\n") if re.match(r"     Experiment \d+: ", q)]; before = max(road, key=lambda q: int(q.split()[1][:-1])); assert int(before.split()[1][:-1]) < n
    state = f"released in {N}" if ok else f"not released: {V[f'{n} failed']} failed"; short = F(short).rstrip(".") if ok else f"{V[f'{n} failed']} failed"; say = f"{title[0].upper() + title[1:]}: {short}; {'released' if ok else 'not released'}."
    timed = f"\nCondition 6, on the owner's quiet Mac, 200 KB with seed 8296: the slowest text {TIMED['v']['slowest_ms']} ms, the middle one {TIMED['v']['middle_ms']} ms, a note at most {TIMED['v']['note']} ms" + (f"; without this change {TIMED['r']['slowest_ms']}, {TIMED['r']['middle_ms']} and {TIMED['r']['note']} ms" if n == 293 else "") + ".\n" if n in (290, 293) else ""
    text = f"## Result\n\nCounted once, together with the others of {names(ends)}, on commit `{COUNTED}` ({link(run)}), judged with this experiment's judge:\n\n```\n" + "\n".join(q[:900] for q in said[n].splitlines()) + "\n```\n" + timed + (f"\n**A second attempt of a job, by the clause on time limits.** {SECOND}\n" if SECOND else "") + ("\n**All conditions hold.** " + f"Released in {N}." if ok else f"\n**{V[f'{n} failed'].capitalize()} did not hold.** The change is not in {N}.") + (f" What went out is the stack without {names(OUT)}, `{WANT}`, on which every check passed ({link(told('checks run'))})." if OUT else "")
    res = {"question": question, "found": short, "decision": state, "plugin": f"{O} with the changes of {N}", "checks": [SI] * 2, "checks_bash_3_2": [SI32] * 2, "checks_windows": [WIN] * 2, "sessions": 0, "turns": 0}
    s = dict(n=n, version=N, prev_version=N, released=True, sessions=0, turns=0, topic=topic, doc=doc[0], result_md=text, changelog="", golden_row=f"| E{n} | {F(tried) if ok else title}; no sessions with a model | {F(found) if ok else short} | {'**' + state + '**' if ok else state} |", analysis_para=f"Experiment {n} (`{doc[0].replace('evals/analysis/', '')}`): {say}", evals_sentence=say[:-1] + f" (experiment {n}).", results=res, edits=[["dev/ROADMAP.md", before + "\n", before + f"\n     Experiment {n}: {title}; {'**' + N + '.**' if ok else state + '.'}\n"]])
    q = Path(tempfile.mkdtemp()) / "spec.json"; q.write_text(json.dumps(s)); r = subprocess.run([sys.executable, "-B", "dev/record.py", str(q)], capture_output=True, text=True); assert r.returncode == 0, (n, r.stderr[-600:])

# --- the handoff
done = {int(k[1:]) for k in json.loads(rd("evals/data/results.json"))["experiments"] if re.fullmatch(r"E\d+", k)}; planned = {int(re.match(r"E(\d+)-", Path(p).name)[1]) for p in glob.glob("evals/analysis/experiments/*/E*-*.md")}; LAST = max(done); wait = sorted(planned - done); none = sorted((set(range(1, LAST)) | {285, 286, 295, 299, 300}) - done - planned)
t = rd(H); t, k = re.subn(rf"Last updated \S+ at {re.escape(O)}, after experiment 281\.", f"Last updated {datetime.date.today()} at {N}, after experiment {LAST}.", t); assert k == 1; a = f"**Released:** {O} on `main`"; assert t.count(a) == 1; t = t.replace(a, a.replace(O, N)); i = t.index("- **Last experiment:** 281."); j = t.index("\n", i); b = t[:i].rstrip("\n"); assert b.endswith("(experiments 274 to 279).")
line = t[i:j]; about = line[line.index("282 is 12 sessions"):re.search(r" 287 to [\d, and]+ are counted in one run", line).start()]; tail = line[line.index(" 285 is kept for"):]
wr(H, b[:-1] + f"; {N}, " + "; ".join(E[n][2] for n in sorted(IN)) + f" (experiments {names(IN)}).\n- **Last experiment:** {LAST}. Planned and waiting: {', '.join(map(str, wait))}. Numbers without a plan yet: {', '.join(map(str, none))}. {about}" + "".join(f" {n} failed and stayed out of {N}." for n in sorted(OUT)) + " 295 is for the paths, near forms and harmless ids that the secret check still gets wrong (rows 64, 68 and 69), 299 closes the gaps in ask mode that a security review found (rows 65 to 67), 300 is for a guard script that ends without an error and has not looked (rows 13 and 41)." + tail + t[j:])

# --- the work list. "Done when" is the owner's and is not touched
def row(n, state, at=None):      # at: where in the row the new state begins; none: the last cell
    t = rd(I); l = [q for q in t.split("\n") if q.startswith(f"| {n} |")]; assert len(l) == 1, n; k = l[0].rfind(" | ") + 3 if at is None else l[0].index(at); wr(I, t.replace(l[0], l[0][:k] + state + " |"))
def after(n, state): t = rd(I); l = one(rf"(?m)^\| {n} \|.*$", t); wr(I, t.replace(l, l.removesuffix(" |") + ". " + state + " |"))      # a repair that failed: the row stays as it is and says so
SLIPS = "a script that ends without an error but has not looked is not noticed (empty, without its last lines or, on a Mac or Linux, with Windows line endings)"
if 291 in IN:
    held = F("Since {{N}} (experiment 291) a file edit in the notes folders is stopped when the guard takes too long, is missing or ends with an error, with Claude Code from 2.1.295 on: {{291 stopped}} of {{291 edits}}, {{291 through r}} let through before".replace("{{N}}", N)); rest = "what a shell command writes, skills, the plugin's log, `CLAUDE.local.md`, Claude Code's own memory, and everything in an older Claude Code are still written unchecked then. The owner decided on 2026-12-24 that a silent guard stops file edits in the notes folders only"
    row(13, f'**part done**, in 0.2.116 (experiment 194) on Ubuntu and macOS, on Windows since 0.2.119 (experiment 199). {held}. **Not met:** "every text": {rest}. And {SLIPS}. **Not met on a loaded machine:** "no clean text": PowerShell 5.1 once took over 7 seconds for a harmless text of 200 KB while five others ran beside it, and refused it. The script check now asks once more when that happens; the plugin itself does not (experiment 231)')
    row(41, f"**part done**, in 0.2.131 (experiment 229): 0 of 40 made-up secrets saved with the guard broken in five ways, 40 before. {held}. **Not met:** {rest}. And {SLIPS}; then the plugin's own saves (`si.sh note`) go through unchecked too, but not those of the PowerShell script. That is repaired later (experiment 300)")
else: [after(n, fail(291)) for n in (13, 41)]
if 292 in IN:
    row(3, F(f"**part done**, in 0.2.132 (experiment 234) and {N} (experiment 292). Met: 1,624 counts on four systems, all as the model had them, and since {N} on Windows without Git Bash too, {{{{292 replays}}}} replays of 200 events; the same text for 200 requests. With Git Bash an ordinary request takes {{{{292 bash least}}}} to {{{{292 bash most}}}} ms longer for the record, 3.6 to 6.5 before. Without Git Bash a request is {{{{292 faster least}}}} to {{{{292 faster most}}}} ms faster than with {O}, because it no longer loads the check for secrets. **Not met there:** the general limit of 5 ms for an ordinary request (point 4 of \"done\"), taken for the record alone: it costs {{{{292 alone least}}}} to {{{{292 alone most}}}} ms") if float(V["292 alone most"]) > 5 else F(f"**done** in {N} (experiment 292; the record itself in 0.2.132, experiment 234): {{{{292 replays}}}} replays of 200 events on Windows, every count the model's, now without Git Bash too. With Git Bash the record costs an ordinary request {{{{292 bash least}}}} to {{{{292 bash most}}}} ms. Without it a request is {{{{292 faster least}}}} to {{{{292 faster most}}}} ms faster than with {O}, but the record alone costs {{{{292 alone least}}}} to {{{{292 alone most}}}} ms"))
    row(40, F(f"**done** in {N} (experiment 292), on GitHub's Windows machines, not on a work laptop: 500 KB in at most {{{{292 paste}}}} ms, and {{{{292 requests}}}} long requests with the same answer as from a plugin that reads 16,000 characters the slow way"))
    row(50, F(f"**part done**, in 0.2.133 (experiment 257) and {N} (experiment 292). Met: the addresses, all five writes by a short path from `.claude`, and {{{{292 keys}}}} of {{{{292 keys of}}}} writes by a PowerShell command that runs in the notes' folders and names none of them; an ordinary command takes {{{{292 command}}}} ms longer. **Not met:** a folder reached through a link or a short name (`CLAUDE~1`), a Windows that is not in `C:\\Windows`, Claude Code 2.1.138 and older, and a Mac or Linux with the PowerShell tool switched on; `docs/limits.md` says so"))
else: [after(n, fail(292)) for n in (3, 40, 50)]
if 287 in IN: row(17, F(f"**done** in {N} (experiment 287), for the bash scripts since 0.2.126 (experiment 213): the PowerShell scripts load an app's part by its name, a check adds a made-up app with one file, and {{{{287 events}}}} events were answered as before. Codex and Copilot were not run with a real model"))
else: after(17, fail(287))
if 288 in IN: row(58, F(f"**part done**, in {N} (experiment 288), by script: {{{{288 not agreed v}}}} of {{{{288 not agreed}}}} changes made without agreement, {{{{288 not agreed r}}}} before. **Not seen yet:** a no with words to a command and a plan answered with words, both at a terminal, as the real app records them"))
else: row(58, "**open**; " + fail(288))
if 289 in IN: row(59, F(f"**part done**, in {N} (experiment 289), by script; no session with the real app: {{{{289 not agreed v}}}} of {{{{289 not agreed}}}} changes made without agreement, {{{{289 not agreed r}}}} before. All three gaps are closed. **Not met:** \"nothing passes\": a form that is not on the list still counts as the user's, so does one that Claude Code appends to the user's own text and one of more than 20,000 bytes that shows only at its end what it is; and edits from the notes page are taken from any message with the page's key (row 67)"))
else: row(59, "**open**; " + fail(289))
for n, s in STATE.items(): row(n, s)
after(41, f"**Not met either:** `undo` never asks the guard: a line with a secret comes back when it was taken out while the guard was broken without an error, or by a version that did not know the value for a secret; seen in {O} and {N}, repaired later (experiment 300)")
# what a check of the list against the repo found on 2026-12-25; no "done when" is touched
def fix(n, a, b): t = rd(I); l = one(rf"(?m)^\| {n} \|.*$", t); assert l.count(a) == 1, (n, a); wr(I, t.replace(l, l.replace(a, b)))
fix(6, "| script part released in 0.2.132", "| **part done**: script part released in 0.2.132"); fix(6, "Left: words given when something is allowed or refused (item 58)", ("Open: what is left of row 58" if 288 in IN else "Open: row 58, words given when something is allowed or refused") + f", and sessions with a real model since {N} (experiment 286, no plan yet)")
fix(7, "**closed, not reached.**", "**dropped**, the goal was not reached.")
size = max((len(rd(p).splitlines()), p) for p in ["plugin/hooks/si.sh", *glob.glob("plugin/hooks/lib/*.sh")]); assert size[0] <= 600, size; fix(16, "the longest 585 lines then and 591 now", f"the longest 585 lines then and {size[0]} in {N} (`{Path(size[1]).name}`)")
fix(19, "all 62 sections and the guard's checks on every push;", f"all 62 sections and the guard's checks on every push, {len(re.findall(r'(?m)^# -{3,}', rd('dev/test_si.py'))) + 1} sections in {N};")
fix(26, "**built** 2026-12-21:", "**waiting** for the owner's switch for GitHub Pages; built 2026-12-21:")
if FAULT == "no": fix(52, "**done** in 0.2.134 (experiment 268):", "**part done**, in 0.2.134 (experiment 268):"); IN_USE = '**Not met:** "every save is answered with Saved". ' + IN_USE
after(52, IN_USE)
for n in sorted(NEW):
    t = rd(I); k = max(x for x in map(int, re.findall(r"(?m)^\| (\d+) \|", t)) if x < n); l = one(rf"(?m)^\| {k} \|.*$", t); wr(I, t.replace(l, l + "\n" + NEW[n]))

added = [l for l in git("diff", "HEAD", "--", ".", ":(exclude)dev/test_*.py", ":(exclude)dev/record.py", ":(exclude)plugin").decode(errors="replace").splitlines() if l.startswith("+") and re.search(r"\{\{|\}\}|\?\?|\[(not |out |)\d{3}\]$|\[end\]|COMMIT TO COME|actions/runs/\)", l)]
if TRY: added = [l for l in added if "actions/runs/)" not in l]
if added: stop("a mark is left:", [l[:200] for l in added[:3]])
what = [s for s, n in (("ask mode hears a no said beside an answer", 288), ("counts only your own messages", 289), ("reads past a long one", 294), ("closed gaps in the secret check" if 290 in IN else "a closed gap in the secret check", 290 if 290 in IN else 293), ("no edit of notes when that check fails", 291), ("faster requests on Windows", 292), ("a skill's try never copies ~/.claude", 298)) if n in IN]
print("words in README:", len(rd("README.md").split())); print(f"{N}: made" + (", A REHEARSAL with made-up numbers" if TRY else "")); print(f"SUBJECT {N}: {', '.join(what)} (experiments {names(IN)})")
