"""Round 43o: day 1 of round 43 (PrefEval, held-out split, Claude Haiku 5.5) on the released plugin 0.2.43,
to see how many of the twenty preferences it kept before the change. Day 1 only."""
from rounds.prefeval import build
globals().update(build("held", "plugin", oneoffs=True))
