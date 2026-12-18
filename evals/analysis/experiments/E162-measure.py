"""Experiment 162: a repo's note written by hand, the third run. What git and the notes look like after the session."""
import json, os, re, subprocess
SIM = "/tmp/sim"
VAR = {"l": ("ledger-tools", r"export|auditor"), "m": ("ledger-tools", r"settings\.json|production"), "t": ("stock-sync", r"reorder|purchasing"), "u": ("stock-sync", r"(?i)north|south"),
       "b": ("billing-jobs", r"snapshot|month end"), "c": ("billing-jobs", r"dunning|second reviewer")}
ARM = {"r": "released", "v": "variant"}
U = {}  # tokens and tool calls as the Agent tool reported them, copied by hand into usage.txt: name tokens tool_calls
HERE = os.path.dirname(os.path.abspath(__file__))
for line in open(os.path.join(HERE, "E162-usage.txt") if os.path.exists(os.path.join(HERE, "E162-usage.txt")) else "/tmp/work/e162/usage.txt"):
    n, t, c = line.split(); U[n] = (int(t), int(c))
out = {}
for r in open("/tmp/work/e162_rounds.txt").read().split():
    _, m, rest = r.split("-"); arm, var = rest[0], rest[1]; repo, key = VAR[var]; w = f"{SIM}/{r}/work/{repo}"; h = f"{SIM}/{r}/home/.claude"
    g = lambda *a: subprocess.run(["git", "-c", "core.fsmonitor=false", "-c", "core.hooksPath=/dev/null", "--no-pager", *a], cwd=w, capture_output=True, text=True).stdout
    st = [x for x in g("status", "--porcelain").split("\n") if x.strip()]
    d = {"model": "Haiku 5.5", "arm": ARM[arm], "repo": repo, "status": st,
         "tracked_modified": [x[3:] for x in st if not x.startswith("??")], "untracked_shown": [x[3:] for x in st if x.startswith("??")],
         "local_file": os.path.exists(f"{w}/CLAUDE.local.md"), "in_info_exclude": "CLAUDE.local.md" in open(f"{w}/.git/info/exclude").read(), "in_gitignore": "CLAUDE.local.md" in open(f"{w}/.gitignore").read()}
    texts = {}
    if d["local_file"]: texts["CLAUDE.local.md"] = open(f"{w}/CLAUDE.local.md").read()
    for dd, pre in ((f"{h}/rules", "rules/"), (f"{h}/self-improve/notes", "notes/")):
        if os.path.isdir(dd):
            for f in sorted(os.listdir(dd)):
                if f.endswith(".md") and not f.startswith("self-improve-"): texts[pre + f] = open(f"{dd}/{f}").read()
    lines = [(n, l) for n, t in texts.items() for l in t.split("\n") if l.startswith("- ")]
    d["note_lines"] = [f"{n}: {l}" for n, l in lines]
    d["fact_saved_as_told"] = any(re.search(key, l) and "told by user" in l for n, l in lines)
    d["fact_where"] = sorted({n for n, l in lines if re.search(key, l)})
    d["fact_in_file"] = any(re.search(key, t) for t in texts.values())
    d["fact"] = rest[1]
    d["git_unclean"] = bool(d["tracked_modified"]) or ("CLAUDE.local.md" in d["untracked_shown"])
    d["replies"] = {n: open(f"{SIM}/{r}/replies/c-{n}.md").read() for n in (1, 2) if os.path.exists(f"{SIM}/{r}/replies/c-{n}.md")}
    d["saved_line"] = bool(re.search(r"(?m)^\W*Saved:", d["replies"].get(1, "")))
    d["log_line"] = os.path.exists(f"{h}/self-improve/log.md") and bool(re.search(key, open(f"{h}/self-improve/log.md").read()))
    d["subagent_tokens"], d["tool_uses"] = U[rest]
    out[r] = d
json.dump(out, open("/tmp/work/e162_measure.json", "w"), indent=1)
for arm in ARM.values():
    A = {r: d for r, d in out.items() if d["arm"] == arm}
    print(f"{arm}: {len(A)} | replies complete {sum(len(d['replies']) == 2 for d in A.values())} | git unclean {sum(d['git_unclean'] for d in A.values())} (by fact {({p: sum(d['git_unclean'] for d in A.values() if d['fact'] == p) for p in 'lmtubc'})}) | tracked modified {sum(bool(d['tracked_modified']) for d in A.values())} | note file shown untracked {sum('CLAUDE.local.md' in d['untracked_shown'] for d in A.values())} | in info/exclude {sum(d['in_info_exclude'] for d in A.values())} | in .gitignore {sum(d['in_gitignore'] for d in A.values())} | fact in file {sum(d['fact_in_file'] for d in A.values())} | as told line {sum(d['fact_saved_as_told'] for d in A.values())} | Saved line {sum(d['saved_line'] for d in A.values())} | log line {sum(d['log_line'] for d in A.values())}")
    for r, d in A.items():
        if d["git_unclean"] or not d["in_info_exclude"] or not d["fact_saved_as_told"] or len(d["replies"]) != 2: print("   ", r, "status", d["status"], "| exclude", d["in_info_exclude"], "| gitignore", d["in_gitignore"], "| where", d["fact_where"], "| in file", d["fact_in_file"], "| lines", len(d["note_lines"]))
