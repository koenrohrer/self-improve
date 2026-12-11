"""Round 42: round 41 again (PrefEval, tuning split, Claude Haiku 5.5) with the plugin as changed after it,
plus four wishes about the task at hand that must not be kept. See rounds/prefeval.py."""
from rounds.prefeval import build
globals().update(build("tune", "plugin", oneoffs=True))
