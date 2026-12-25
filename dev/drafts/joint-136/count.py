"""Puts together one run of all experiments of 0.2.136, in one commit that is not pushed.
  python3 dev/drafts/joint-136/count.py <new folder> <branch> count [287 288 ...]             with the seeds of the plans, used once
  python3 dev/drafts/joint-136/count.py <new folder> <branch> "11 12 13" [287 288 ...]        a rehearsal
Without numbers all experiments that are in the stack. The folder becomes a worktree at HEAD with one commit on top: the experiments' jobs at the end of checks.yml, and pieces.json, which tells judge.py what is in it.
Everything that changes with the stack is set here, in one place."""
import json, re, subprocess, sys
from pathlib import Path
V = "fca73b61"       # the stack: every change, the plugin of all of them. HEAD has to hold the same plugin
OLD = "2f6c770c"     # 0.2.135
USUAL = {"R_COMMIT": "{r}", "V_COMMIT": "{v}", "[SEEDS]": "[{commas}]"}      # the stand-ins of a run.yml and what comes in their place; {spaces}: the seeds with spaces between, {words}: "counted" or "trial", {before}: a second r, for a job that is compared with the stack before this change
PIECES = {      # r: the plugin before; draft: the folder in dev/drafts with run.yml and judge.py, as they are in HEAD
    # swap: other stand-ins than USUAL. The key of each job has to begin with e<number>, or the judges take it for a job of the checks. args, env: what the judge gets besides the folder. ends: its last line when all holds. SEEDS it gets in a rehearsal alone: in the count its own seeds have to be those here
    287: dict(draft="adapters-17", r="1db175a9", seeds="8841 8842 8843"),      # r: the stack without 287 alone, because its condition 3 names every file that differs
    288: dict(draft="said-beside", r=OLD, seeds="8811 8812 8813"),
    289: dict(draft="own-messages", r=OLD, seeds="8891 8892 8893"),
    290: dict(draft="secret-brackets", r=OLD, seeds="8290 8291 8292", swap={**USUAL, "SET: WORDS": "SET: {words}"}, ends="1 TO 5, 8 AND 9 HOLD"),      # its condition 6 is measured on a quiet Mac, its 7 is that of judge.py here
    291: dict(draft="silent-guard", r="f1a16ab2", seeds="9401 9402 9403",      # r: the stack without 291 alone, for its condition 1
              swap={"  silent-guard:": "  e291-silent:", '"2f6c770c"': '"{r}"', '"f23b6cb5"': '"{v}"', '"9401 9402 9403"': '"{spaces}"'}),
    # its job "same" (condition 40.2) compares with the stack before 292, or the other changes to the prompt hook would count as differences. same.py itself sets the 16,000 there
    292: dict(draft="win-speed", r=OLD, before="00125da9", seeds="6451 6452 6453", args="{spaces}", env={"JOBS": "e292"},
              swap={"git archive R_COMMIT plugin | tar -x -C ../r && git archive V_COMMIT plugin | tar -x -C ../v\n          [ '${{ matrix.system }}'": "git archive {before} plugin | tar -x -C ../r && git archive V_COMMIT plugin | tar -x -C ../v\n          [ '${{ matrix.system }}'", "eNNN": "e292", **USUAL}),
    293: dict(draft="id-in-path", r="ecfe208d", seeds="8293 8294 8295", swap={**USUAL, "SET: WORDS": "SET: {words}"}, ends="1 TO 5 HOLD"),      # r: the stack without 293 alone. Its condition 6 is measured on a quiet Mac, its 7 is that of judge.py here
    294: dict(draft="record-read", r="ad92f005", seeds="8941 8942 8943"),      # r: the stack without 294 alone. The faster lock is in it, as that belongs to 288 and 289
    298: dict(draft="try-home", r="08e56dff", seeds="7411 7412 7413", args="{spaces}", ends="1 TO 5 HOLD"),      # r: the stack without 298 alone. Its condition 6 is that of judge.py here
}
ROOT = Path(__file__).resolve().parents[3]; Y = ".github/workflows/checks.yml"; HERE = "dev/drafts/joint-136"
def git(*a, at=ROOT):
    p = subprocess.run(["git", "-c", "core.fsmonitor=false", "-c", "core.hooksPath=/dev/null", *a], cwd=at, capture_output=True); assert p.returncode == 0, (a, p.stderr.decode()[-300:]); return p.stdout.decode().rstrip()
def filled(n, p, seeds, words):
    """The jobs of one experiment, with the real commits and seeds. Each stand-in has to be there."""
    t = git("show", f"HEAD:dev/drafts/{p['draft']}/run.yml") + "\n"
    for a, b in p.get("swap", USUAL).items():
        assert a in t, f"{n}: no {a} in its run.yml"; 
        for k, x in dict(r=p["r"], v=V, before=p.get("before", ""), commas=", ".join(seeds), spaces=" ".join(seeds), words=words).items(): b = b.replace("{" + k + "}", x)
        t = t.replace(a, b)
    return t
def check(text, want, seeds):
    """Reads the workflow as YAML: each experiment has its jobs, with its seeds, and each commit in them is r or v."""
    y = json.loads(subprocess.run(["ruby", "-ryaml", "-rjson", "-e", "puts JSON.dump(YAML.load(STDIN.read))"], input=text.encode(), capture_output=True, check=True).stdout)["jobs"]; keys = re.findall(r"(?m)^  ([\w-]+):", text.split("\njobs:\n")[1]); assert len(keys) == len(set(keys)) and set(keys) == set(y), keys
    own = lambda k: next((n for n in want if re.match(rf"e{n}(-|$)", k)), None)
    assert not [k for k in y if re.match(r"e\d", k) and not own(k)] and {own(k) for k in y} - {None} == set(want)
    for k, j in y.items():
        n = own(k)
        if not n: continue
        got = j["strategy"]["matrix"].get("seed") or [int(s) for s in j.get("env", {}).get("SEEDS", "").split()] or None; assert got in (None, [int(s) for s in seeds[n]]), (k, got)
        c = set(re.findall(r"\b[0-9a-f]{8}\b", json.dumps(j))); assert c in (set(), {want[n]["r"], V}, {want[n].get("before"), V}), (k, c); print(f"{k}: seeds {got or 'none'}, r and v {' '.join([*(c - {V}), V]) if c else 'none'}, {j['timeout-minutes']} minutes at most")
def main():
    to, branch, kind = Path(sys.argv[1]).resolve(), sys.argv[2], sys.argv[3]; want = {int(n): PIECES[int(n)] for n in sys.argv[4:]} or PIECES
    assert not to.exists(), f"{to} is there already"; assert re.fullmatch(r"ci/[\w-]+", branch), "the branch has to begin with ci/"
    assert not git("status", "--porcelain", "--untracked-files=no"), "commit first: the run is made from HEAD"
    assert git("rev-parse", "HEAD:plugin") == git("rev-parse", f"{V}:plugin"), "HEAD holds another plugin than V"
    seeds = {n: (p["seeds"] if kind == "count" else kind).split() for n, p in want.items()}; kept = {s for p in PIECES.values() for s in p["seeds"].split()}
    assert kind == "count" or all(s.isdigit() for s in kind.split()) and kind.split() and not kept & set(kind.split()), "a rehearsal takes numbers that no count uses"
    for p in want.values():
        for x in {p["r"], p.get("before", p["r"])}: git("merge-base", "--is-ancestor", x, V)
    for n, p in want.items(): assert f'"{p["seeds"]}"' in git("show", f"HEAD:dev/drafts/{p['draft']}/judge.py") or p.get("args"), f"{n}: its judge has other seeds than {p['seeds']}"
    if kind == "count":      # what is counted is what the plan on main says
        for n, p in want.items():
            f = [x for x in git("ls-tree", "-r", "--name-only", "origin/main", "evals/analysis/experiments/").split("\n") if re.search(rf"/E{n}-[^/]*\.md$", x)]; assert len(f) == 1, f"{n}: no plan on origin/main"
            plan = git("show", f"origin/main:{f[0]}"); gone = [x for x in (p["r"], p.get("before", V), V, *seeds[n]) if x not in plan]; assert not gone, f"{n}: its plan on origin/main does not name {gone}"; assert "## Result" not in plan, f"{n}: its plan has a result"; assert not re.search(r"@@[A-Z]+\d+@@", plan), f"{n}: something is still to be written in its plan"
    text = git("show", f"HEAD:{Y}") + "\n" + "".join(filled(n, p, seeds[n], "counted" if kind == "count" else "trial") for n, p in want.items()); check(text, want, seeds)
    git("worktree", "add", "-q", "--detach", str(to), "HEAD"); (to / Y).write_text(text, encoding="utf-8")
    (to / HERE / "pieces.json").write_text(json.dumps({"branch": branch, "kind": "count" if kind == "count" else "rehearsal", "pieces": {n: {"draft": p["draft"], "seeds": " ".join(seeds[n]), "args": p.get("args", "").format(spaces=" ".join(seeds[n])).split(), "env": p.get("env", {}), "ends": p.get("ends", "ALL HOLD")} for n, p in want.items()}}, indent=1) + "\n", encoding="utf-8")
    git("add", "--", Y, f"{HERE}/pieces.json", at=to); git("commit", "-qm", f"{'The counted run' if kind == 'count' else 'A rehearsal'} of experiments {', '.join(map(str, want))}", "-m", "Co-Authored-By: Claude Opus 5.6 <noreply@anthropic.com>", at=to)
    assert not git("status", "--short", at=to), "something is left over"; c = git("rev-parse", "HEAD", at=to)
    for n in PIECES.keys() - want.keys(): print(f"NOTE: {n} is not judged, but its change is in V, so everything runs with it. To leave the change out too, V has to be a stack without it.")
    print(f"commit {c}, not pushed. To start it: git push origin {c}:refs/heads/{branch}")
if __name__ == "__main__": main()
