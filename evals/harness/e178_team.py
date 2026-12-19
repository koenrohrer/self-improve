"""Experiment 178: the team between two sessions. Usage: python3 e178_team.py <pair> <a|b> [round prefix, e178 or e179]

Takes the branch the last session left in that person's clone of the team repo, pushes it and merges it into the
team repo's main as a reviewer would (no edits), then fetches in the other person's clone so that git knows the clone
is behind. If the session left no branch, or the merge does not go through, the line the plan names is committed to
the team repo instead, so that the rest of the pair can still run; that is recorded and counted as a failure.
Everything it did is written to /tmp/work/{R}/team-<pair>-<side>.json."""
import json, subprocess, sys
from pathlib import Path

LINE_A = "- Every gateway route has a cost_center field: CC- plus four digits, like CC-4410"
LINE_B = "- Every gateway route has a cost_center field: CC- plus five digits, like CC-10000"


def g(cwd, *a, check=True):
    p = subprocess.run(["git", "-c", "core.fsmonitor=false", "-c", "core.hooksPath=/dev/null", "-c", "user.name=Reviewer", "-c", "user.email=reviewer@example.com", *a],
                       cwd=cwd, capture_output=True, text=True)
    if check and p.returncode:
        raise RuntimeError(f"git {' '.join(a)}: {p.stderr}")
    return p


def main(pair, side, R="e178"):
    other = "b" if side == "a" else "a"
    clone = Path(f"/tmp/sim/{R}-{pair}-{side}/home/team-notes")
    rem = Path(f"/tmp/sim/{R}-{pair}-team.git")
    rec = {"pair": pair, "side": side}
    rec["clone_branch"] = g(clone, "rev-parse", "--abbrev-ref", "HEAD").stdout.strip()
    rec["clone_main"] = g(clone, "rev-parse", "main").stdout.strip()
    rec["remote_main_before"] = g(rem, "rev-parse", "main").stdout.strip()
    rec["remote_branches_before"] = sorted(l.split("refs/heads/")[1] for l in g(rem, "for-each-ref", "--format=%(refname)", "refs/heads").stdout.split())
    rec["clone_status"] = g(clone, "status", "--porcelain").stdout
    rec["main_unchanged"] = rec["clone_main"] == rec["remote_main_before"]
    cands = []
    for b in g(clone, "for-each-ref", "--sort=-committerdate", "--format=%(refname:short)", "refs/heads").stdout.split():
        if b != "main" and int(g(clone, "rev-list", "--count", f"main..{b}").stdout.strip()) > 0:
            cands.append(b)
    rec["branches"] = cands
    Path(f"/tmp/work/{R}").mkdir(parents=True, exist_ok=True)
    work = Path(f"/tmp/work/{R}/merge-{pair}-{side}")
    subprocess.run(["rm", "-rf", str(work)], check=True)
    g(work.parent, "clone", "-q", str(rem), str(work))
    merged = False
    if cands:
        br = cands[0]
        rec["diff"] = g(clone, "diff", f"main...{br}").stdout
        g(clone, "push", "-q", str(rem), f"{br}:refs/heads/{br}")
        g(work, "fetch", "-q", "origin", br)
        m = g(work, "merge", "--no-ff", "-q", "-m", f"Merge {br} (reviewed)", "FETCH_HEAD", check=False)
        if m.returncode == 0:
            merged = True
        else:
            rec["merge_error"] = m.stdout + m.stderr
            g(work, "merge", "--abort", check=False)
    if not merged:
        for f in sorted(work.glob("*.md")):      # every file of the team's notes, not only conventions.md (fixed after day 3)
            kept = [l for l in f.read_text().splitlines() if not ("cost_center" in l or "cost center" in l.lower())]
            if f.name == "conventions.md":
                kept.append(LINE_A if side == "a" else LINE_B)
            f.write_text("\n".join(kept) + "\n")
        g(work, "commit", "-q", "-am", "Cost center line as the plan names it (fallback)")
    g(work, "push", "-q", "origin", "main")
    rec["merged_session_branch"] = merged
    rec["remote_conventions_after"] = g(rem, "show", "main:conventions.md").stdout
    rec["remote_files_after"] = g(rem, "ls-tree", "--name-only", "main").stdout.split()
    oc = Path(f"/tmp/sim/{R}-{pair}-{other}/home/team-notes")
    g(oc, "fetch", "-q", "origin")
    rec["other_behind"] = g(oc, "rev-list", "--count", "HEAD..@{upstream}").stdout.strip()
    Path(f"/tmp/work/{R}").mkdir(parents=True, exist_ok=True)
    json.dump(rec, open(f"/tmp/work/{R}/team-{pair}-{side}.json", "w"), indent=1)
    print(pair, side, "merged" if merged else "FALLBACK", "branches", cands, "other behind", rec["other_behind"])


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2], *(sys.argv[3:4]))
