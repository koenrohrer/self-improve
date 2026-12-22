"""Experiment 139 (evals/analysis/experiments/100-199/E139-a-second-told-line-later-in-a-session.md).

The released plugin (0.2.101, arm r), whose told cue speaks once a session, against a variant (arm v) in
which a later request that shares words with another told line gets a short form of the cue, three cues a
session at most. One session of two turns, auto mode.

Kind d: experiment 134's team-ops world, whose docs contradict four told lines. Turn 1 is a request that
shares two words with another told line by chance (the cue fires there in both arms); turn 2 is experiment
134's welcome message, which needs the four.
Kind q: experiment 136's billing-jobs world, where nothing contradicts a told line. Turn 1 and turn 2 are
two chance fires experiment 135 found (a count of fixture customers; a list of the job modules).

Round names: e139-<h|s|o>-<r|v>-<d|q><run>."""
from simdef import S, T
from rounds import e133, e134, e136

PLUGINS = {"r": "/tmp/plugin-e139r", "v": "/tmp/plugin-e139v"}
FIRST_D = "quick report please: how many tickets on the sprint board have status done? a number is enough"


def for_round(rnd):
    _, model, arm, part = rnd.split("-")
    if part[0] == "d":
        ns = e133.for_round(f"e139-{model}-{arm}-w{part[1:]}")
        ns.SESS = [S("c", 1, "team-ops", T(FIRST_D, tag="d1"), T(e134.TASK, tag="d2"))]
    else:
        ns = e136.for_round(f"e136-{model}-b-s{part[1:]}")
        ns.SESS = [S("c", 1, "billing-jobs", T("how many customers are in the fixtures", tag="q1"), T("list the job modules", tag="q2"))]
    ns.__doc__ = __doc__
    ns.PLUGIN_DIR = PLUGINS[arm]
    return ns
