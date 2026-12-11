"""Round 38: the nine plain statements of round 25 on Claude Opus 5.5, light level (0.2.41).

Round 31 ran them on Sonnet 5.5. Opus gets the same: short rules, no line on a prompt in which the hook saw nothing."""
from rounds.r25 import *  # noqa: F401,F403
from rounds.r25 import SEED_HOME  # noqa: F401

STEER = "auto"
MODEL = "claude-opus-5-5"
