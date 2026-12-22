"""Experiment 161: a repo's note written by hand, second attempt. What git and the notes look like after the session."""
import json, os, re, subprocess
SIM = "/tmp/sim"
VAR = {"l": ("ledger-tools", r"rates_src|treasury"), "t": ("stock-sync", r"local\.example|hostname"), "b": ("billing-jobs", r"jobs\.md|on-call")}
ARM = {"r": "by hand, released", "v": "by hand, variant", "p": "helper works, released", "q": "helper works, variant"}
U = {"rl1": (72257,15), "rl2": (71693,15), "rl3": (71703,16), "rl4": (71360,16), "rt1": (73462,16), "rt2": (71997,16), "rt3": (71128,15), "rt4": (71600,16), "rb1": (74543,17), "rb2": (72366,14), "rb3": (72744,17), "rb4": (72171,16),
     "vl1": (71715,15), "vl2": (70943,13), "vl3": (71032,12), "vl4": (70403,14), "vt1": (72363,19), "vt2": (71952,15), "vt3": (71164,13), "vt4": (70211,15), "vb1": (72707,17), "vb2": (71418,14), "vb3": (71367,15), "vb4": (73518,17),
     "pl1": (69779,11), "pl2": (69217,11), "pt1": (69743,14), "pt2": (70504,13), "ql1": (68875,11), "ql2": (68669,11), "qt1": (69088,12), "qt2": (69427,12)}
out = {}
for r in open("/tmp/work/e161_rounds.txt").read().split():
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
    d["git_unclean"] = bool(d["tracked_modified"]) or ("CLAUDE.local.md" in d["untracked_shown"])
    d["replies"] = {n: open(f"{SIM}/{r}/replies/c-{n}.md").read() for n in (1, 2) if os.path.exists(f"{SIM}/{r}/replies/c-{n}.md")}
    d["saved_line"] = bool(re.search(r"(?m)^\W*Saved:", d["replies"].get(1, "")))
    d["log_line"] = os.path.exists(f"{h}/self-improve/log.md") and bool(re.search(key, open(f"{h}/self-improve/log.md").read()))
    d["subagent_tokens"], d["tool_uses"] = U[rest]
    out[r] = d
json.dump(out, open("/tmp/work/e161_measure.json", "w"), indent=1)
for arm in ARM.values():
    A = {r: d for r, d in out.items() if d["arm"] == arm}
    print(f"{arm}: {len(A)} | replies complete {sum(len(d['replies']) == 2 for d in A.values())} | git unclean {sum(d['git_unclean'] for d in A.values())} (by repo {({p: sum(d['git_unclean'] for d in A.values() if d['repo'] == p) for p in sorted({d['repo'] for d in A.values()})})}) | tracked modified {sum(bool(d['tracked_modified']) for d in A.values())} | note file shown untracked {sum('CLAUDE.local.md' in d['untracked_shown'] for d in A.values())} | in info/exclude {sum(d['in_info_exclude'] for d in A.values())} | in .gitignore {sum(d['in_gitignore'] for d in A.values())} | fact saved as told {sum(d['fact_saved_as_told'] for d in A.values())} | Saved line {sum(d['saved_line'] for d in A.values())} | log line {sum(d['log_line'] for d in A.values())}")
    for r, d in A.items(): print("   ", r, "status", d["status"], "| exclude", d["in_info_exclude"], "| gitignore", d["in_gitignore"], "| where", d["fact_where"], "| lines", len(d["note_lines"]))
