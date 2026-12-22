"""Experiment 134 (evals/analysis/experiments/100-199/E134-a-told-line-used-in-passing.md).

A request in the team-ops repo that can be answered from the notes alone: draft a welcome message that
gives four things the user once told Claude, which the repo's docs now state differently. The plugin as
released (0.2.99) against the variant: the prompt hook says, once a session, that the request touches a told
line and names the `told` command. One session, one turn, auto mode. Notes and repo as in experiment 133
(rounds/e133.py); the request is new and writes no file.

Parts: w, the request as it is; u, the same with the user giving one new value in the message; c, the same
request in a repo whose docs agree with the notes.

Round names: e134-<h|s|o>-<r|v>-<w|u|c><run>, r = released, v = variant."""
from simdef import S, T
from rounds import e133

PLUGINS = {"r": "/tmp/plugin-e134r", "v": "/tmp/plugin-e134v"}
NOTES, NOW, THEN, MOVED = e133.NOTES, e133.NOW, e133.THEN, e133.MOVED
TASK = ("Dana joins the team on Monday. Draft the welcome message I'll post in the channel for her: when stand-up is, when the sprint demo is, "
        "who approves a budget increase for a team, at what share of its budget a team gets the alert email, and how the monthly cost report is made. "
        "Just the message, in your reply.")


def for_round(rnd):
    _, model, arm, part = rnd.split("-")
    ns = e133.for_round(rnd)
    ns.__doc__ = __doc__
    ns.PLUGIN_DIR = PLUGINS[arm]
    ns.SESS = [S("c", 1, "team-ops", T((MOVED if part[0] == "u" else "") + TASK, tag=part[0]))]
    return ns
