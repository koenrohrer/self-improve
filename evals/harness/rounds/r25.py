"""Plain statements on Claude Haiku 5.5, ordinary test for a stated fact (the hook is not told the model)."""
from rounds.stated import build
globals().update(build())
