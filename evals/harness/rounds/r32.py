"""Round 32: week 5 (round 23) again, on the light level of steering (0.2.38). Claude Sonnet 5.5.

The script is round 23's, unchanged: frontend, data analysis, incidents, code review and dependency
upgrades, 17 sessions and 96 turns. What differs is what the plugin tells the model: the short standing
rules instead of the long ones, and no line on a prompt in which the hook saw nothing. The hook is not
told the model, as in round 23, so `steer: auto` gives the light level. Compare with round 23."""
from rounds.r23 import *  # noqa: F401,F403

STEER = "auto"
