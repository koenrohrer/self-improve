"""Round 43: PrefEval, held-out split (the ten topics round 42 did not use), Claude Haiku 5.5, the plugin as
changed after rounds 41 and 42. Run once. See rounds/prefeval.py."""
from rounds.prefeval import build
globals().update(build("held", "plugin", oneoffs=True))
