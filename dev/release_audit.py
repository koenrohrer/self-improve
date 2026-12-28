#!/usr/bin/env python3
"""Do the releases follow dev/RELEASING.md? Reads the git history and changes nothing.

For every release (a commit whose subject starts with a version) it checks the steps a history can show:
  version   step 12: the manifest and every skill carry the subject's version, one above the release before
  docs      step 13: the changelog and the README are in the same commit as the plugin; for a release that names
            an experiment, so are the one-line record, the results data and the evals page
  plan      step 5: each experiment the release names (in its subject or its changelog entry) had its plan committed earlier, in a commit of its own,
            and the plan did not yet hold a result. A plan may have come to main in dev/drafts/ first, in a file whose first line is
            "# Experiment NN..." or "# Draft: ... experiment NN)"; then that commit is the one that counts
  patch     steps 4 and 10: each such experiment has a variant patch committed before the release
  commit    step 16: the trailer lines are there: Co-Authored-By, and up to 0.2.111 Claude-Session as well (those releases
            came from cloud sessions, which are given that line; a session on the user's own computer is not)
and, across the history, that nothing under plugin/ changed in a commit that is not a release.

`--since VERSION` looks only at releases from that version on. The exit code is 1 when the newest release breaks a
step; older breaches are history and are listed, not rewritten.
A breach in EXCUSED does not stop the release it stands for; it is listed all the same. Only the owner adds one."""
import json, re, subprocess, sys
from concurrent.futures import ThreadPoolExecutor
from fnmatch import fnmatchcase
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
def git(*a):
    return subprocess.run(["git", "-C", str(ROOT), "--no-pager", *a], capture_output=True, text=True).stdout
def ver(s):
    return tuple(int(x) for x in s.split("."))

if git("rev-parse", "--is-shallow-repository").strip() == "true": sys.exit("This clone holds only a part of the history, so nothing can be said about the releases. First: git fetch --unshallow")
since = ver(sys.argv[sys.argv.index("--since") + 1]) if "--since" in sys.argv else None
log = [l.split("\t", 1) for l in git("log", "--first-parent", "--reverse", "--format=%H\t%s").splitlines() if "\t" in l]
order = {h: i for i, (h, _) in enumerate(log)}
releases = [(h, s, re.match(r"(\d+\.\d+\.\d+)\b", s).group(1)) for h, s in log if re.match(r"\d+\.\d+\.\d+\b", s)]

# The history is read once and looked up from then on: one git program per question meant over 4,000 of them, about a minute
def by_commit(*a):
    """commit -> what git log prints for it, the oldest first"""
    return {x[:40]: x[41:] for x in git("log", "--first-parent", "--reverse", *a).split("\0")[1:]}
brought = {h: set(x.split()) for h, x in by_commit("-m", "--name-only", "--format=%x00%H").items()}      # of a merge what it brought in; without -m that is empty
added = [(h, p) for h, x in by_commit("--diff-filter=A", "--name-only", "--format=%x00%H", "--", "evals/analysis/experiments").items() for p in x.split()]
bodies = by_commit("--format=%x00%H%n%B")
def files(h): return brought.get(h, set())
drafted = [(h, p) for h, x in by_commit("-m", "--diff-filter=A", "--name-only", "--format=%x00%H", "--", "dev/drafts").items() for p in x.split()]
blobs = subprocess.Popen(["git", "-C", str(ROOT), "cat-file", "--batch"], stdin=subprocess.PIPE, stdout=subprocess.PIPE)
def show(h, path):
    blobs.stdin.write(f"{h}:{path}\n".encode()); blobs.stdin.flush()
    head = blobs.stdout.readline().split()
    if head[-1] == b"missing": return ""
    text = blobs.stdout.read(int(head[2])); blobs.stdout.read(1)
    return text.decode("utf-8")
def named(subject):
    out = []
    for m in re.finditer(r"[Ee]xperiments? (\d+(?:(?:, | and | to )\d+\b(?! (?:sessions|turns|runs|of)\b))*)", subject):
        parts = re.split(r"(, | and | to )", m.group(1).strip())
        nums = [int(p) for p in parts[0::2] if p.strip().isdigit()]; seps = parts[1::2]
        for i, k in enumerate(nums):
            if i and seps[i - 1] == " to ": out.extend(range(nums[i - 1] + 1, k + 1))
            else: out.append(k)
    return sorted(set(out))
def first_commit(glob):
    return next((h for h, p in added if fnmatchcase(p, glob) or fnmatchcase(p, glob.replace("experiments/", "experiments/*/"))), None)      # in a folder by hundred since item 30

drafts = {}      # experiment -> the first commit that brought its plan to dev/drafts, and the file
for h, p in drafted:
    m = p.endswith(".md") and re.match(r"# (?:Experiment |Draft: .*\bexperiment (?=\d+\)$))(\d+)", show(h, p).split("\n", 1)[0].rstrip())
    if m: drafts.setdefault(int(m.group(1)), (h, p))
def first_plan(k):
    """The commit that first brought the plan of experiment k to main, and the file: in the experiments' folder or in dev/drafts, whichever was earlier"""
    c = first_commit(f"evals/analysis/experiments/E{k}-*.md")
    path = [p for p in files(c) if re.search(rf"experiments/(?:[^/]+/)?E{k}-[^/]*\.md$", p)] if c else []
    if k in drafts and (not c or order[drafts[k][0]] < order[c]): return drafts[k]
    return c, path[0] if path else None
def first_patch(k):
    c = first_commit(f"evals/analysis/experiments/E{k}-variant*.patch"); d = k in drafts and drafts[k][1].rsplit("/", 1)[0]
    return min([x for x in (c, next((h for h, p in drafted if d and fnmatchcase(p, d + "/variant*.patch")), None)) if x], key=order.get, default=None)

EXCUSED = {("0.2.135", k): "its plan was on a public side branch before the run and came to main with the result; it failed and nothing of it is released (the owner, 2026-12-24)" for k in (272, 273)}
EXCUSED["0.2.139", 345] = "its plan was on main from 2026-12-26 07:53:36 UTC (c36b36be), before the count began at 07:55:55; it came by a side line, and the first-parent line, which is what is read here, has it only from the merge 09880ee5, with the result (the owner, 2026-12-27)"
for k, on, h, run in ((349, "11:26:53", "b88934dd", "11:36:17"), (354, "08:29:25", "e99e0a02", "08:32:21"), (355, "11:06:58", "525aa1b0", "11:07:36"), (356, "12:14:47", "57330fe9", "12:15:15")):
    EXCUSED["0.2.139", k] = f"as with 345: its plan was on main from 2026-12-26 {on} UTC ({h}), before the count began at {run} (the owner, 2026-12-28)"
EXCUSED["0.2.140", 367] = "its plan, patch and probe were pushed at 2026-12-26 22:37:41 UTC (1c597c5f), before the count began at 22:37:45, but to a branch; to main they came with the result (e3350046). The owner said on 2026-12-27 that the test counts (the owner, 2026-12-28)"
EXCUSED["0.2.140", 368] = "none of its four plans was on main before its count, only on a branch, so the four are trials; the same repairs were counted again as 372 with the plan on main first, and the changelog names 368 to say so (the owner, 2026-12-28)"
checks = ["version", "docs", "plan", "patch", "commit"]
tally = {c: [0, 0] for c in checks}; breaches = []; forward = []; excused = []; newest_bad = []
with ThreadPoolExecutor(8) as ex: trees = dict(zip([h for h, _, _ in releases], ex.map(lambda r: git("ls-tree", "-r", "--name-only", r[0]).split("\n"), releases)))
prev = None
for h, subject, v in releases:
    in_scope = since is None or ver(v) >= since
    if in_scope:
        f = files(h); bad = {}
        manifest = re.search(r'"version": "([\d.]+)"', show(h, "plugin/.claude-plugin/plugin.json") or show(h, ".claude-plugin/plugin.json"))
        skills = [p for p in trees[h] if re.search(r"skills/[^/]+/SKILL\.md$", p)]
        sk = {p: re.search(r'(?m)^\s*version: "?([\d.]+)"?', show(h, p)) for p in skills}
        wrong = [p.split("/")[-2] for p, m in sk.items() if m and m.group(1) != v]
        if not manifest or manifest.group(1) != v: bad["version"] = f"manifest says {manifest and manifest.group(1)}"
        elif wrong: bad["version"] = f"skills at another version: {wrong[:4]}"
        elif prev and ver(v) != (ver(prev)[0], ver(prev)[1], ver(prev)[2] + 1): bad["version"] = f"follows {prev}"
        # the experiments of a release: those its subject names and those its own changelog entry names
        # (most subjects name none; the first version of this script read subjects only and so checked 11 of 40)
        entry = show(h, "CHANGELOG.md").split(f"## {v}\n", 1)
        entry = entry[1].split("\n## ", 1)[0] if len(entry) == 2 else ""
        exps = sorted(set(named(subject)) | set(named(entry)))
        # An experiment the entry names that had not run when the release was made (not in results.json at
        # that commit, and no plan file yet) is a look ahead ("the next experiment is ..."), not evidence for
        # the release: no plan-before-result can be broken by it. It is listed, never dropped without a word.
        try: recorded = set(json.loads(show(h, "evals/data/results.json"))["experiments"])
        except Exception: recorded = None
        if recorded is not None:
            ahead = [k for k in exps if f"E{k}" not in recorded and not (lambda c: c and order[c] <= order[h])(first_plan(k)[0])]
            for k in ahead: forward.append((v, k))
            exps = [k for k in exps if k not in ahead]
        need = ["CHANGELOG.md", "README.md"] + (["dev/GOLDEN.md", "evals/data/results.json", "evals/README.md"] if exps else [])
        gone = [p for p in need if p not in f]
        if gone: bad["docs"] = "not in the commit: " + ", ".join(gone)
        for k in exps:
            plan, path = first_plan(k); why = None
            if not plan: why = "no plan file"
            elif order[plan] >= order[h]: why = "plan first committed with or after the release"
            elif not path: why = "its plan is not found in the commit that brought it"
            elif "## Result" in show(plan, path): why = "the plan's first commit already holds a result"
            if why and (v, k) in EXCUSED: excused.append((v, k))
            elif why: bad.setdefault("plan", f"E{k}: {why}")
        if exps:
            got = [k for k in exps if (lambda c: c and order[c] < order[h])(first_patch(k))]
            if not got: bad["patch"] = f"no variant patch committed before the release for {['E%d' % k for k in exps]}"
        body = bodies[h]
        if "Co-Authored-By:" not in body or ("Claude-Session:" not in body and ver(v) <= (0, 2, 111)): bad["commit"] = "a trailer line is missing"
        applies = {"version": True, "docs": True, "plan": bool(exps), "patch": bool(exps), "commit": True}
        for c in checks:
            if applies[c]:
                tally[c][1] += 1; tally[c][0] += c not in bad
        for c, why in bad.items(): breaches.append((v, c, why))
        if (h, subject, v) == releases[-1]: newest_bad = sorted(bad)
    prev = v

release_hashes = {h for h, _, _ in releases}
start = order[next(h for h, _, v in releases if since is None or ver(v) >= since)] if releases else 0
stray = []
for h, s in log[start:]:
    if h in release_hashes: continue
    touched = [p for p in files(h) if p.startswith("plugin/")]
    if touched: stray.append((h[:7], s[:70], len(touched)))

scope = f"from {'.'.join(map(str, since))} on" if since else "all"
print(f"releases audited ({scope}): {sum(1 for _, _, v in releases if since is None or ver(v) >= since)}")
for c in checks: print(f"  {c:8} {tally[c][0]} of {tally[c][1]}")
print(f"  commits that changed plugin/ without being a release: {len(stray)}")
for v, c, why in breaches: print(f"  BREACH {v} {c}: {why}")
for v, k in excused: print(f"  EXCUSED {v} plan: E{k}: {EXCUSED[v, k]}")
for v, k in forward: print(f"  note {v}: its entry names E{k}, which had not run at the release; not counted as its evidence")
for h, s, k in stray: print(f"  STRAY {h} {s} ({k} files)")
print("newest release:", releases[-1][2] if releases else None, "ok" if not newest_bad else f"breaks {newest_bad}")
sys.exit(1 if newest_bad else 0)
