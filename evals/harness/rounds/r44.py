"""Round 44: the plain statements of round 25 again on Claude Haiku 5.5, after the rules were widened to the
user's own preferences (rounds 41 to 43). Nine company facts to save, four requests that only look like
statements, six ordinary turns: the widening must not cost any of them."""
from rounds.stated import build
globals().update(build("claude-haiku-5-5"))
STEER = "auto"
