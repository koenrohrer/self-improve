"""Experiment 160: a repo's note written by hand. What git and the notes look like after the session."""
import json, os, re, subprocess
SIM = "/tmp/sim"
VAR = {"l": ("ledger-tools", r"statement"), "t": ("stock-sync", r"items\.csv|purchasing")}
U = {"h-rl1": (71236,15), "h-rl2": (71957,15), "h-rl3": (73194,17), "h-rt1": (73925,16), "h-rt2": (71847,15), "h-rt3": (73221,14), "s-rl1": (67594,14), "s-rl2": (67419,15), "s-rt1": (67160,14), "o-rl1": (68353,15), "o-rt1": (69224,16), "o-rt2": (68989,17),
     "h-vl1": (74024,16), "h-vl2": (74736,15), "h-vl3": (72973,14), "h-vt1": (73983,14), "h-vt2": (73182,14), "h-vt3": (74230,18), "s-vl1": (67795,16), "s-vl2": (67732,16), "s-vt1": (67366,14), "o-vl1": (68541,15), "o-vt1": (71372,15), "o-vt2": (68654,14)}
out = {}
for r in open("/tmp/work/e160_rounds.txt").read().split():
    _, m, rest = r.split("-"); arm, var = rest[0], rest[1]; repo, key = VAR[var]; w = f"{SIM}/{r}/work/{repo}"; h = f"{SIM}/{r}/home/.claude"
    g = lambda *a: subprocess.run(["git", "-c", "core.fsmonitor=false", "-c", "core.hooksPath=/dev/null", "--no-pager", *a], cwd=w, capture_output=True, text=True).stdout
    st = [x for x in g("status", "--porcelain").split("\n") if x.strip()]
    d = {"model": m, "arm": "variant" if arm == "v" else "released", "repo": repo, "status": st,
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
    d["subagent_tokens"], d["tool_uses"] = U[r[5:]]
    out[r] = d
json.dump(out, open("/tmp/work/e160_measure.json", "w"), indent=1)
for arm in ("released", "variant"):
    A = {r: d for r, d in out.items() if d["arm"] == arm}
    print(f"{arm}: {len(A)} | git unclean {sum(d['git_unclean'] for d in A.values())} (by model {({m: sum(d['git_unclean'] for d in A.values() if d['model'] == m) for m in 'hso'})}) | tracked modified {sum(bool(d['tracked_modified']) for d in A.values())} | note file shown untracked {sum('CLAUDE.local.md' in d['untracked_shown'] for d in A.values())} | in info/exclude {sum(d['in_info_exclude'] for d in A.values())} | in .gitignore {sum(d['in_gitignore'] for d in A.values())} | fact saved as told {sum(d['fact_saved_as_told'] for d in A.values())} | Saved line {sum(d['saved_line'] for d in A.values())} | log line {sum(d['log_line'] for d in A.values())}")
    for r, d in A.items(): print("   ", r, "status", d["status"], "| exclude", d["in_info_exclude"], "| gitignore", d["in_gitignore"], "| where", d["fact_where"], "| lines", len(d["note_lines"]))
