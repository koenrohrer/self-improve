"""Score the secret guard on CredData (Samsung, Apache 2.0): https://github.com/Samsung/CredData

CredData is a set of files from 337 public GitHub repositories in which people reviewed every line that
looks like it might hold a credential and labelled it: T (a credential), F (not one), X (cannot tell; left
out here). The values are obfuscated by the dataset's own script but keep their shape.

Each labelled line is shown to the guard the way a note would be: as the text of a Write to a notes file.
The guard refuses or lets it pass. That gives two numbers:

- caught: of the lines with a value labelled T, the share the guard refuses;
- false alarms: of the lines on which every labelled value is F, the share the guard refuses.

The repositories are split in two by their id. Patterns are tuned on the "tune" half only; the "held" half is
scored once the patterns are fixed, and that is the number to report.

Usage:  python3 score_creddata.py <CredData folder, after its download_data.py has run> [--half tune|held|all]
                                  [--limit N] [--jobs N] [--out results.json] [--misses misses.tsv]
                                  [--guard another/secret-guard.sh]
The dataset is not part of this repository: clone it, run its download_data.py, and point this script at it.
"""
import argparse
import collections
import csv
import json
import os
import subprocess
import sys
import tempfile
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

GUARD = Path(__file__).resolve().parents[2] / "plugin" / "hooks" / "secret-guard.sh"


def half_of(repo):          # the split: by the repository's id, so no repository is in both halves
    return "tune" if int(repo[:6], 16) % 2 == 0 else "held"


def rows(root, half, limit):
    out = []
    for f in sorted((root / "meta").glob("*.csv")):
        for r in csv.DictReader(open(f, encoding="utf-8")):
            if r["GroundTruth"] not in ("T", "F"):
                continue
            if half != "all" and half_of(r["RepoName"]) != half:
                continue
            out.append(r)
    return out[:limit] if limit else out


CACHE = {}


def text_of(root, r):
    p = root / r["FilePath"]
    if p not in CACHE:
        if len(CACHE) > 200:
            CACHE.clear()
        try:
            CACHE[p] = p.read_text(encoding="utf-8", errors="replace").splitlines()
        except OSError:
            CACHE[p] = None
    lines = CACHE[p]
    if lines is None:
        return None
    a, b = int(r["LineStart"]), int(r["LineEnd"])
    return "\n".join(lines[a - 1:min(b, a + 39)])[:6000]       # a key block can run to many lines; 40 are enough to see it


def refused(text, home):
    payload = json.dumps({"tool_name": "Write", "tool_input": {"file_path": "/home/u/.claude/rules/dataset.md", "content": "- " + text}}, ensure_ascii=False)
    p = subprocess.run(["bash", str(GUARD)], input=payload, capture_output=True, text=True,
                       env={"HOME": home, "PATH": os.environ["PATH"]})
    return '"deny"' in p.stdout


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("root"); ap.add_argument("--half", default="tune", choices=["tune", "held", "all"])
    ap.add_argument("--limit", type=int, default=0); ap.add_argument("--jobs", type=int, default=4)
    ap.add_argument("--out"); ap.add_argument("--misses")
    ap.add_argument("--guard", help="another copy of secret-guard.sh to score, for a before-and-after comparison")
    a = ap.parse_args()
    global GUARD
    if a.guard:
        GUARD = Path(a.guard).resolve()
    root = Path(a.root)
    rs = rows(root, a.half, a.limit)
    # Several values on one line are labelled separately. The guard sees the line, so the line counts as a
    # credential when any value on it is one, and as a non-credential only when none is.
    merged = {}
    for r in rs:
        k = (r["FilePath"], r["LineStart"], r["LineEnd"])
        if k not in merged or (r["GroundTruth"] == "T" and merged[k]["GroundTruth"] != "T"):
            merged[k] = r
    rs = list(merged.values())
    home = tempfile.mkdtemp()
    texts = [text_of(root, r) for r in rs]
    keep = [(r, t) for r, t in zip(rs, texts) if t and t.strip()]
    with ThreadPoolExecutor(a.jobs) as ex:
        verdicts = list(ex.map(lambda rt: refused(rt[1], home), keep))
    tot = collections.Counter(); hit = collections.Counter(); misses = []
    for (r, t), v in zip(keep, verdicts):
        k = (r["GroundTruth"], r["Category"].split(":")[0])
        tot[k] += 1; hit[k] += v
        tot[(r["GroundTruth"], "ALL")] += 1; hit[(r["GroundTruth"], "ALL")] += v
        if a.misses and ((r["GroundTruth"] == "T") != v):
            misses.append((r["GroundTruth"], r["Category"], r["FilePath"], r["LineStart"], t.replace("\t", " ").replace("\n", " \\n ")[:300]))
    res = {"half": a.half, "lines": len(keep), "missing_files": len(rs) - len(keep), "caught": {}, "false_alarms": {}}
    for (gt, cat), n in sorted(tot.items(), key=lambda kv: (-kv[1], kv[0])):
        res["caught" if gt == "T" else "false_alarms"][cat] = [hit[(gt, cat)], n]
    t_all, f_all = res["caught"].get("ALL", [0, 0]), res["false_alarms"].get("ALL", [0, 0])
    print(f"{a.half}: {len(keep)} labelled lines ({res['missing_files']} without a file)")
    print(f"  caught       {t_all[0]} of {t_all[1]} credentials ({100 * t_all[0] / max(1, t_all[1]):.1f}%)")
    print(f"  false alarms {f_all[0]} of {f_all[1]} non-credentials ({100 * f_all[0] / max(1, f_all[1]):.2f}%)")
    for name in ("caught", "false_alarms"):
        print(f"  {name} by category:")
        for cat, (h, n) in res[name].items():
            if cat != "ALL" and n >= 20:
                print(f"    {cat:28s} {h:5d} of {n:5d}  {100 * h / n:5.1f}%")
    if a.out:
        Path(a.out).write_text(json.dumps(res, indent=1) + "\n")
    if a.misses:
        with open(a.misses, "w", encoding="utf-8") as f:
            for m in misses:
                f.write("\t".join(m) + "\n")


if __name__ == "__main__":
    sys.exit(main())
