"""Experiment 43 (evals/analysis/experiments/000-099/E43-pick-the-topic-from-the-index.md): a second attempt at experiment
42's sentence, for the level of steering that Claude Sonnet 5.5 gets.

Round names: e43-s-<arm>-<case><run>. Arm a, the plugin as released (0.2.61). Arm e, the variant: on a turn where
the hook would otherwise say nothing and the request named no unloaded topic, it says that some notes are not
loaded, to pick the topic from the index and read its one file, and not to search the notes folder. Cases q and
k as in experiment 41."""
from rounds import e41


def for_round(rnd):
    _, model, arm, run = rnd.split("-")
    ns = e41.for_round(f"e41-{model}-{arm}-{run}")
    ns.__doc__ = __doc__
    return ns
