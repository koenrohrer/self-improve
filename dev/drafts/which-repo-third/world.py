#!/usr/bin/env python3
"""The worlds of plan.md (experiment 374): those of experiment 365 (dev/drafts/which-repo-second/world.py) with new rules and without the arm for the one line. No model is started here.
A value of 365 may not come back either. Every command stands at the top of dev/drafts/which-repo/world.py."""
import importlib.util, sys
from pathlib import Path

sys.dont_write_bytecode = True
HERE = Path(__file__).resolve().parent
spec = importlib.util.spec_from_file_location("world_365", HERE.parent / "which-repo-second/world.py"); N = importlib.util.module_from_spec(spec); spec.loader.exec_module(N)
J, W, K = N.J, N.W, N.K
W.HERE = W.E.HERE = HERE      # a session calls this file, and readers.json lies here
K.SEED = "374"
W.ARMS.pop("l")      # 365 has compared the one line already
N.OLD.append(HERE.parent / "which-repo-second/rules.py")
if __name__ == "__main__": W.main()
