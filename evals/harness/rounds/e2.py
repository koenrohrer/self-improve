"""Experiment 2 (evals/analysis/experiments/000-099/E2-wide-test-on-haiku.md): experiment 1's 80 messages on Claude Haiku 5.5,
with the hook's ordinary test for a stated fact (e2-ordinary) and with the wide one (e2-wide)."""
from rounds import e1


def for_round(rnd):
    return e1.for_round(rnd, model="claude-haiku-5-5")
