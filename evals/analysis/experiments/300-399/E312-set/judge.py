#!/usr/bin/env python3
"""What was kept, for the readers, and the pass rule. The plan: plan.md. All of it is experiment 310's judge.py, with the same limits, on the worlds of this folder.

  judge.py pack <folder> <main|broken> <out>                      the sessions in a drawn order, in two files <out>-1.json and <out>-2.json, without arm or world
  judge.py split <folder> <reader 1> <reader 2> <out>             the messages on which two readers differ, for the third
  judge.py sums <folder> <reader 1> <reader 2> [<reader 3>]       the counts and conditions 1 to 3. A reader's answers may lie in several files: a.json,b.json"""
import importlib.util, sys
from pathlib import Path

sys.dont_write_bytecode = True
HERE = Path(__file__).resolve().parent; sys.path.insert(0, str(HERE))
import world as W                                                                    # before 310's judge.py, whose own "import world" then gets this one

spec = importlib.util.spec_from_file_location("e310judge", W.ROOT / "evals/analysis/experiments/300-399/E310-set/judge.py")
K = importlib.util.module_from_spec(spec); spec.loader.exec_module(K)
assert K.W is W and K.J.W is W and Path(W.__file__).resolve().parent == HERE
K.HERE, K.__doc__ = HERE, __doc__
ids, pack, kept, flip, sums, LINE, TALK, main = K.ids, K.pack, K.J.kept, K.flip, K.sums, K.LINE, K.TALK, K.main

if __name__ == "__main__": main()
