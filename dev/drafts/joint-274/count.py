"""Puts together the counted run of experiments 274 to 280, in one commit that is not pushed.
  python3 dev/drafts/joint-274/count.py <new folder> [274 275 ...]      without numbers all of them; name only some to leave the others out
The folder becomes a worktree at BASE with one commit on top: the drafts' files with the real numbers and seeds in them, and their jobs at the end of checks.yml. judge.py reads which ones are in it."""
import json, re, subprocess, sys
from pathlib import Path
# the three commits that can still change; the plans, the patches and the sets are made from them
GUARD = "eb502b66"     # 279: the plugin with the narrowed guard, side/guard-1
BEFORE = "c3a62280"    # 280: the stack without its change
BASE = "e5c3b271"      # side/stack-135c: BEFORE and 280's change, so main and every change; the jobs of the checks run on it
OLD = "17fce3e7"       # 278: the two scripts of its control
PIECES = {      # draft: its folder in dev/drafts at the commit "at"; None: E278-set, beside its plan. names: what stands in for the number there
    274: dict(draft="lock-cd", at="1ebb7eb2", r="ddf8f833", v="cf6ccfc0", seeds="8714 8715 8716", names=["e53-"], default="8711 8712 8713"),
    275: dict(draft="dialog-answers", at="1ebb7eb2", r="cf6ccfc0", v="e99386be", seeds="8724 8725 8726", names=["e6-"], default="8721 8722 8723"),
    276: dict(draft="dialog-reply", at="cf0b6621", r="e99386be", v="17fce3e7", seeds="8741 8742 8743", names=["eNNN-"], default="8741 8742 8743"),
    277: dict(draft="dialog-note", at="8da050c4", r="17fce3e7", v="4bb8c8f9", seeds="8761 8762 8763", names=["eMNO-"], default="8761 8762 8763"),
    278: dict(draft="notice", at=None, r="17fce3e7", v="0a6f7da8", seeds="", names=["eNNN-"], default=""),
    279: dict(draft="guard-writes", at=GUARD, r="0a6f7da8", v=GUARD, seeds="8781 8782 8783", names=["eGRD-"], default="8781 8782 8783"),
    # its condition 11 wants the checks to run on v's plugin, to the byte. So v is BASE, and r the merge before that change came in. They differ by the same change as ddf8f833 and 1bb8a03d
    280: dict(draft="meaning-5", at="c61186e8", r=BEFORE, v=BASE, seeds="8301 8302 8303", names=["eMMM-"], default="", data=["set", "work"], repaired=["judge.py"]),
}
HERE = Path(__file__).resolve().parent; FILES = ("run.yml", "judge.py", "judge.md", "probe.py", "record.py", "shadow.py")
def git(*a, at=HERE.parents[2]):
    p = subprocess.run(["git", "-c", "core.fsmonitor=false", "-c", "core.hooksPath=/dev/null", *a], cwd=at, capture_output=True); assert p.returncode == 0, (a, p.stderr.decode()[-300:]); return p
def files(p):
    if not p["at"]: return {f.name: f.read_text(encoding="utf-8") for f in (HERE.parents[2] / "evals/analysis/experiments/200-299/E278-set").iterdir() if f.name in FILES}
    names = git("ls-tree", "--name-only", f"{p['at']}:dev/drafts/{p['draft']}").stdout.decode().split(); return {f: git("show", f"{p['at']}:dev/drafts/{p['draft']}/{f}").stdout.decode() for f in names if f in FILES}
def filled(n, p):
    """The draft's files with the real number, commits and seeds. A repaired one is taken from beside the plan."""
    out = files(p); out.update({f: (HERE.parents[2] / f"evals/analysis/experiments/200-299/E{n}-set/{f}").read_text(encoding="utf-8") for f in p.get("repaired", ())}); swap = {"R_COMMIT": p["r"], "V_COMMIT": p["v"], "OLD_COMMIT": OLD, "SEED_LIST": p["seeds"], "[SEEDS]": "[" + p["seeds"].replace(" ", ", ") + "]"}
    for f, t in out.items():
        for a in p["names"]: t = re.sub(r"\b" + a, f"e{n}-", t)
        if f == "run.yml":
            for a, b in swap.items(): t = t.replace(a, b)
        if f in ("judge.py", "judge.md") and p["default"]: assert f != "judge.py" or t.count(f'"{p["default"]}"') == 1, (n, f); t = t.replace(p["default"], p["seeds"])
        out[f] = t
    left = re.findall(r"R_COMMIT|V_COMMIT|OLD_COMMIT|SEEDS\]|SEED_LIST|\beNNN|\beMNO|\beMMM|\beGRD|\be53-|\be6-", out["run.yml"] + out["judge.py"]); assert not left, (n, left); return out
def check(text, want):
    """Reads the workflow as YAML: every job of the pieces is there once, with its seeds, and each commit is one of the piece's own."""
    y = json.loads(subprocess.run(["ruby", "-ryaml", "-rjson", "-e", "puts JSON.dump(YAML.load(STDIN.read))"], input=text.encode(), capture_output=True, check=True).stdout); keys = re.findall(r"(?m)^  ([\w-]+):", text.split("\njobs:\n")[1]); assert len(keys) == len(set(keys)) and set(keys) == set(y["jobs"]), keys
    for n, p in want.items():
        mine = {k: j for k, j in y["jobs"].items() if k.startswith(f"e{n}-")}; assert mine, n; seeds = [int(s) for s in p["seeds"].split()]
        for k, j in mine.items():
            got = j["strategy"]["matrix"].get("seed"); runs = "\n".join(s.get("run", "") for s in j["steps"]); assert got in (None, seeds), (k, got); c = re.findall(r"git archive (\w+) plugin", runs) or [j["env"][k] for k in "RV" if k in j.get("env", {})]; assert c in ([], [p["r"], p["v"]]), (k, c); print(f"{k}: seeds {got or j.get('env', {}).get('APP_RUNS', 'none')}, commits {' '.join(c) or 'none'}, on {len(j['strategy']['matrix'].get('os') or j['strategy']['matrix']['include'])} systems, {j['timeout-minutes']} minutes at most")
    others = [k for k in y["jobs"] if re.match(r"e\d", k) and not any(k.startswith(f"e{n}-") for n in want)]; assert not others, others
def main():
    to = Path(sys.argv[1]).resolve(); want = {int(n): PIECES[int(n)] for n in sys.argv[2:]} or PIECES; assert not to.exists(), f"{to} is there already"; assert GUARD and BEFORE and BASE, "GUARD, BEFORE or BASE is still missing"
    for n, p in want.items():
        for a, b in ((p["r"], p["v"]), (p["v"], BASE)): git("merge-base", "--is-ancestor", a, b)
        for x in p.get("data", ()): f = f"dev/drafts/{p['draft']}/{x}"; assert git("rev-parse", f"{p['at']}:{f}").stdout == git("rev-parse", f"{BASE}:{f}").stdout, f"{f} is another one in BASE"      # compared by its hash, not opened
    new = {n: filled(n, p) for n, p in want.items()}; Y = ".github/workflows/checks.yml"
    text = git("show", f"{BASE}:{Y}").stdout.decode().rstrip("\n") + "\n" + "".join(x["run.yml"].rstrip("\n") + "\n" for x in new.values()); check(text, want)
    git("worktree", "add", "-q", "--detach", str(to), BASE); (to / Y).write_text(text, encoding="utf-8")
    add = [Y, "dev/drafts/joint-274/pieces.json"]; (to / "dev/drafts/joint-274").mkdir(parents=True, exist_ok=True)
    for n, p in want.items():
        d = to / "dev/drafts" / p["draft"]; d.mkdir(parents=True, exist_ok=True)
        for f, t in new[n].items(): (d / f).write_text(t, encoding="utf-8"); add.append(f"dev/drafts/{p['draft']}/{f}")
    (to / add[1]).write_text(json.dumps({n: p["draft"] for n, p in want.items()}) + "\n", encoding="utf-8")
    git("add", "--", *add, at=to); names = [str(n) for n in want]; git("commit", "-qm", f"The counted run of experiments {', '.join(names)}", "-m", "Co-Authored-By: Claude Opus 5.6 <noreply@anthropic.com>", at=to)
    assert not git("status", "--short", at=to).stdout, "something is left over"; c = git("rev-parse", "HEAD", at=to).stdout.decode().strip()
    for n, p in PIECES.items():
        if n not in want: print(f"NOTE: {n} is not counted, but its change is in BASE ({BASE}), so the jobs of the checks run with it. To leave the change out too, set BASE to a commit without it.")
    print(f"count commit {c}, not pushed. To start it: git push origin {c}:refs/heads/ci/count-274")
if __name__ == "__main__": main()
