"""Experiment 35 (evals/analysis/experiments/000-099/E35-the-count-again-eight-an-arm.md): experiment 34's file without
headings again, eight Haiku profiles an arm.

Round names: e35-h-<arm>-<start><run>. Arm a, the plugin as released (0.2.60); arm b, experiment 34's variant.
Start i: day 1 in the incidents repo and day 2 in analytics; start n: the other way round."""
from rounds import e34


def for_round(rnd):
    _, model, arm, run = rnd.split("-")
    ns = e34.for_round(f"e34-{model}-{arm}-n{run}")
    ns.__doc__ = __doc__
    return ns
