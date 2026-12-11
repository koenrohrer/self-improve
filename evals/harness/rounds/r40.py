"""Round 40: week 5 (round 23) on Claude Haiku 5.5 with the plugin as it is now (0.2.42).

Round 24 ran this script on Haiku 5.5 with 0.2.32 and missed the bar on stated facts (17 of 24) and on undo.
Since then: the wide test for stated facts on a small model (0.2.33), the note after a bare "Got it." (0.2.33),
the guard on "undo that" after a turn that saved nothing (0.2.33), and the note command (0.2.39). The hook is
told the model, so `steer: auto` gives the full level: the long rules and a line on every prompt."""
from rounds.r23 import *  # noqa: F401,F403

STEER = "auto"
MODEL = "claude-haiku-5-5"
