#!/usr/bin/env python3
"""Which lines of CredData do two versions of the guard decide differently?  differ.py <CredData> <half> <guard r> <guard v>. The values are other people's: of a line that is no credential it prints the words around it, with every longer or numbered piece masked; of a credential only where it stands."""
import re, sys, tempfile
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
sys.path.insert(0, "evals/guard"); import score_creddata as sc
root, home, merged = Path(sys.argv[1]), tempfile.mkdtemp(), {}
for r in sc.rows(root, sys.argv[2], 0):
    k = (r["FilePath"], r["LineStart"], r["LineEnd"])
    if k not in merged or (r["GroundTruth"] == "T" and merged[k]["GroundTruth"] != "T"): merged[k] = r
keep = [(r, t) for r, t in ((r, sc.text_of(root, r)) for r in merged.values()) if t and t.strip()]; got = []
for g in sys.argv[3:5]:
    sc.GUARD = Path(g).resolve()
    with ThreadPoolExecutor(6) as ex: got.append(list(ex.map(lambda x: sc.refused(x[1], home), keep)))
for (r, t), a, b in zip(keep, *got):
    if a != b: print("DIFFERS", "r refuses" if a else "v refuses", r["GroundTruth"], r["Category"], r["FilePath"], r["LineStart"], "" if r["GroundTruth"] == "T" else re.sub(r"[A-Za-z0-9+/=_~-]*[0-9][A-Za-z0-9+/=_~-]*|[A-Za-z]{17,}", lambda m: f"<{len(m.group())}>" if len(m.group()) > 5 else re.sub("[0-9]", "9", m.group()), t)[:260].replace("\n", " | "))
print("DONE", sys.argv[2], len(keep))
