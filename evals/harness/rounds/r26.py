"""Plain statements on Claude Haiku 5.5, wide test for a stated fact (the hook is told the model at session start)."""
from rounds.stated import build
globals().update(build("claude-haiku-5-5"))
