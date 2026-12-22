"""Experiment 42 (evals/analysis/experiments/000-099/E42-the-sentence-on-both-models.md): experiment 41's question again, on
Claude Haiku 5.5 and Claude Sonnet 5.5 with both arms alongside.

Round names: e42-<model>-<arm>-<case><run>. Arm a, the plugin as released (0.2.61). Arm d, the variant: on a request
that named no unloaded topic the hook says that some notes are not loaded; where the hook has more to say, that
sentence comes first. Cases q and k as in experiment 41."""
from rounds import e41


def for_round(rnd):
    _, model, arm, run = rnd.split("-")
    ns = e41.for_round(f"e41-{model}-{arm}-{run}")
    ns.__doc__ = __doc__
    return ns
