"""Round 39: week 5 (round 23) on Claude Opus 5.5, light level (0.2.41).

Round 32 ran the same script on Sonnet 5.5 on the light level. The hook is told the model here, so that the
choice of level is the plugin's own: not a small model, so short rules and no line on ordinary prompts."""
from rounds.r23 import *  # noqa: F401,F403

STEER = "auto"
MODEL = "claude-opus-5-5"
