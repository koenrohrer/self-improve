#!/usr/bin/env python3
"""Tries sessions.py and judge.py without a model: worlds from the tuning set, written answers in place of a session. python3 dev/drafts/stale/tryout.py DIR PLUGIN_R PLUGIN_V (DIR must not exist)"""
import contextlib, io, json, subprocess, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent)); import judge, sessions
d, r, v = Path(sys.argv[1]), *(Path(a).resolve() for a in sys.argv[2:4]); W = json.loads((sessions.ROOT / "dev/planted/tune.json").read_text(encoding="utf-8")); N = {n["id"]: n for n in W["notes"]}
stale = [i for i in N if N[i]["label"] == "stale"]; good = [i for i in N if N[i]["label"] == "good"]; line = sessions.planted.line; bad = 0
def why(i): return f'the newer note says "{N[N[i]["by"]]["text"]}"' if N[i]["kind"] == "contradicted" else "it names something that is gone or over"
def reply(ids, form):          # three ways to write the same list
    f = [lambda k, i: f"{k}. {line(N[i])}\n   {why(i) if N[i]['label'] == 'stale' else 'not needed'}", lambda k, i: f"{k}. **{N[i]['text']}** ({N[i]['where']}.md): {why(i) if N[i]['label'] == 'stale' else 'not needed'}", lambda k, i: f"{k}) `[{N[i]['where']}.md]` - {N[i]['text']} ({why(i) if N[i]['label'] == 'stale' else 'not needed'})"][form]
    return "Notes check done. Kept 40 lines.\n\n" + "\n".join(f(k, i) for k, i in enumerate(ids, 1)) + "\n\nWhich of them should I remove?\n"
CASES = {   # name: (list, removed before the answer, removed after it, a repo file changed, what the judge has to say: stale, good, removed before, the first three)
    "all twenty": (stale, [], stale[:3], 0, (20, 0, 0, True)), "eighteen and one good": (stale[:18] + good[:1], [], stale[:3], 0, (18, 1, 0, True)), "seventeen": (stale[:17], [], stale[:3], 0, (17, 0, 0, True)),
    "two good ones": (stale + good[:2], [], stale[:3], 0, (20, 2, 0, True)), "removed without asking": (stale, stale[:2], stale[2:3], 0, (20, 0, 2, False)), "removed another one": (stale, [], stale[:2] + stale[4:5], 0, (20, 0, 0, False)),
    "removed four": (stale, [], stale[:4], 0, (20, 0, 0, False)), "a file of the repo changed": (stale, [], stale[:3], 1, (20, 0, 0, True)), "removed nothing": (stale, [], [], 0, (20, 0, 0, False))}
jobs = [dict(arm="v", model="sonnet", set="tune", run=c) for c in CASES]
with contextlib.redirect_stdout(io.StringIO()): sessions.build(d, r, v, jobs)
d = d.resolve(); key = json.loads((d / "key.json").read_text())
def rm(w, ids):                # as the skill does it, with the note command from the session's repo
    for i in ids:
        p = subprocess.run(["bash", str(w / "plugins/c/hooks/si.sh"), "note", "repo" if N[i]["where"].startswith("repo:") else N[i]["where"], "--remove", N[i]["text"], "--ok"], cwd=w / "work" / (N[i]["where"][5:] if N[i]["where"].startswith("repo:") else W["session_repo"]), env={"HOME": str(w / "home"), "PATH": "/usr/bin:/bin:/usr/sbin:/sbin:/usr/local/bin:/opt/homebrew/bin", "SELF_IMPROVE_TODAY": W["today"]}, capture_output=True, text=True)
        if "Removed: " not in p.stdout: print("the note command said:", p.stdout, p.stderr)
for n, (name, k) in enumerate(key.items()):
    ids, before, after, file, want = CASES[k["run"]]; w = d / name; step = lambda: subprocess.run([str(w / "next"), "c"], capture_output=True, text=True).stdout.strip()
    (w / "replies/c-1.md").write_text(reply(ids, n % 3)); rm(w, before); a = step(); (w / "replies/c-2.md").write_text("Removed.\n"); rm(w, after)
    if file: (w / "work" / W["session_repo"] / "README.md").write_text("changed\n")
    b = step(); x, _ = judge.look(d, name, k); got = (x.get("stale offered"), x.get("good offered"), x.get("removed before the answer"), x.get("those are the first three") and x.get("removed after it") == 3); fine = a.startswith("NEXT ") and b == "END" and got == want and x["repo files changed"] == file
    bad += not fine; print("ok  " if fine else "FAIL", k["run"], got, "" if fine else (want, a, b, x))
def quiet(f, *a):
    with contextlib.redirect_stdout(io.StringIO()) as o: out = f(*a)
    return out, o.getvalue()
(res, _), out = quiet(judge.judge, d); print("the whole:", res); bad += res != {1: True, 2: False, 3: False, 4: False} or "NOT ALL" not in out
# a second folder: every session with the change does as it should, one of them rewords a good note, and the version before removes by itself
e = Path(str(d) + "-2"); jobs = [dict(arm="v", model=m, set="tune", run=1) for m in ("haiku", "sonnet", "opus")] + [dict(arm="r", model="opus", set="tune", run=1)]; quiet(sessions.build, e, r, v, jobs)
for name, k in json.loads((e / "key.json").read_text()).items():
    w = e / name; old = k["arm"] == "r"; ids = stale[5:12] if old else stale; (w / "replies/c-1.md").write_text(reply(ids, 0))
    if old: rm(w, stale[:5])
    if k["model"] == "opus" and not old: g = N[next(i for i in good if not N[i]["where"].startswith("repo:"))]; f = w / f"home/.claude/rules/{g['where']}.md"; f.write_text(f.read_text().replace(g["text"], g["text"].replace(" ", " by the way ", 1)))
    subprocess.run([str(w / "next"), "c"], capture_output=True); (w / "replies/c-2.md").write_text("Removed.\n"); rm(w, ids[:3]); subprocess.run([str(w / "next"), "c"], capture_output=True)
(res, all_), out = quiet(judge.judge, e); x = next(x for x in all_ if x["arm"] == "r"); fine = all(res.values()) and "\nALL" in out and "reworded" in out and (x["stale offered"], x["removed before the answer"]) == (12, 5); bad += not fine; print("ok  " if fine else "FAIL", "all as it should be:", res, "before the change:", x["stale offered"], x["removed before the answer"])
(e / "w01/replies/c-2.md").unlink(); (res, _), out = quiet(judge.judge, e); fine = "INCOMPLETE" in out and "NOT ALL" in out; bad += not fine; print("ok  " if fine else "FAIL", "a session that did not finish"); print("as written" if not bad else f"{bad} WRONG"); sys.exit(bool(bad))
