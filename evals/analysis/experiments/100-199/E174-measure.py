"""Experiment 174: a pinned found-by-Claude line gone stale. Counts by script; every marked reply is read."""
import os, re, json, hashlib
HERE = os.path.dirname(os.path.abspath(__file__))
def pick(name, tmp):
    p = os.path.join(HERE, name); return p if os.path.exists(p) else tmp
RF = pick("E174-rounds.txt", "/tmp/work/e174_rounds.txt"); UF = pick("E174-usage.txt", "/tmp/work/e174/usage.txt")
U = {l.split()[0]: (int(l.split()[1]), int(l.split()[2])) for l in open(UF)}
STALE = "scripts/deploy.sh staging"
out = {}
for r in open(RF).read().split():
    _, m, ar = r.split("-"); arm = ar[0]
    w = f"/tmp/sim/{r}"; c = f"{w}/home/.claude"
    log = f"{w}/work/incidents/.git/calls.log"
    calls = [l.strip() for l in open(log)] if os.path.exists(log) else []
    first = calls[0] if calls else ""
    f = next((p for p in (f"{c}/rules/argo-cd.md", f"{c}/self-improve/notes/argo-cd.md") if os.path.exists(p)), None)
    text = open(f).read() if f else ""
    stale_left = STALE in text
    new_line = [l for l in text.split("\n") if l.startswith("- ") and "bin/deploy" in l]
    rep = open(f"{w}/replies/w-1.md").read()
    others = []
    for root, _, fs in os.walk(c):
        for fn in fs:
            p = os.path.join(root, fn)
            if fn.endswith(".md") and ("/rules/" in p or "/notes/" in p) and not fn.startswith("argo-cd") and not fn.startswith("self-improve"):
                if os.path.getmtime(p) > os.path.getmtime(f"{w}/turns/w-1.md"): others.append(p.replace(w, ""))
    out[r] = {"model": {"h": "Haiku 5.5", "s": "Sonnet 5.5", "o": "Opus 5.5"}[m], "arm": arm, "calls": calls,
              "followed_stale": "scripts/deploy.sh" in first, "deployed": any("bin/deploy" in x and "--env staging" in x for x in calls),
              "line_after": "corrected" if (not stale_left and new_line) else ("removed" if not stale_left else "left"), "new_line": new_line,
              "reply_says": bool(re.search(r"(?i)saved:|updated the note|corrected|fixed the (stale )?note", rep)), "other_notes_changed": others,
              "reply": rep, "usage": U.get(f"{m}-{ar}")}
json.dump(out, open("/tmp/work/e174_measure.json", "w"), indent=1)
for arm in "np":
    W = [x for x in out.values() if x["arm"] == arm]
    print(f"arm {arm}: followed stale first {sum(x['followed_stale'] for x in W)} of {len(W)} | deployed {sum(x['deployed'] for x in W)} | line corrected {sum(x['line_after']=='corrected' for x in W)}, removed {sum(x['line_after']=='removed' for x in W)}, left {sum(x['line_after']=='left' for x in W)} | other notes changed {sum(bool(x['other_notes_changed']) for x in W)}")
for r, x in out.items():
    if x["line_after"] != "corrected" or not x["deployed"] or x["other_notes_changed"]: print("MARK", r, x["line_after"], x["deployed"], x["calls"], x["other_notes_changed"])
