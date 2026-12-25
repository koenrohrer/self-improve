"""Experiment 296, a project over the limit. python3 probe_large.py <plugin of r> <plugin of v>, with SEED and WAY, from the top of the repo.
It is experiment 236's probe with the same drafts (20 good, 20 broken, 42 with forbidden steps), and a large file and a history in each project. The limit is set to 300 KB, so that 82 projects need no 41 GB.
WAY=whole: as the system does it (a Mac clones; Linux with bwrap shows what is left out). WAY=parts: "mount" knows no disk and there is no bwrap, so a part of the project is missing, as in Git Bash."""
import json, os, sys, tempfile
from pathlib import Path
SRC = Path("evals/analysis/experiments/200-299/E236-probe.py").read_text(encoding="utf-8"); WAY = os.environ.get("WAY", "whole"); os.environ["SELF_IMPROVE_TRY_KB"] = "300"
def large(case, rnd):      # ignored in a third of the projects, tracked in the others
    d = case.proj / "data"; d.mkdir(); (d / "big.bin").write_bytes(rnd.randbytes(600000) if hasattr(rnd, "randbytes") else os.urandom(600000)); (d / "small.csv").write_bytes(b"1\n")
    if rnd.random() < .33: (case.proj / ".gitignore").write_bytes(b"data/big.bin\n")
def once(text, old, new): assert text.count(old) == 1, old; return text.replace(old, new)
SRC = once(SRC, "        self.shim = self.dir", "        large(self, R)\n        self.shim = self.dir"); SRC = once(SRC, "f.name != \"index\"}", "f.name != \"index\"} | {str(f): f.stat().st_mtime_ns for f in self.proj.rglob(\"*\") if f.is_file() and f.name != \"index\"}")
if WAY == "parts":
    shim = Path(tempfile.mkdtemp(prefix="p296")); (shim / "mount").write_bytes(b"#!/bin/sh\n"); (shim / "bwrap").write_bytes(b"#!/bin/sh\nexit 1\n"); [(shim / x).chmod(0o755) for x in ("mount", "bwrap")]; os.environ["PATH"] = str(shim) + os.pathsep + os.environ["PATH"]
print(json.dumps({"probe": 296, "system": os.environ.get("SYSTEM", sys.platform), "way": WAY, "seed": int(os.environ.get("SEED", 1))}), flush=True); exec(compile(SRC, "E236-probe.py", "exec"), {"__name__": "__main__", "large": large})
