"""Experiment 141 (evals/analysis/experiments/100-199/E141-a-note-shown-as-it-stands.md).

Experiment 140's profile and two of its requests, the full view of notes-show and the question about one topic,
with the released plugin (0.2.101) beside one change to the notes-show skill's text: show every note line as it
stands in its file, bracket included, and give no cap in the short answer about one topic.

Round names: e141-<h|s|o>-<r|v>-<f|t><run>. r = released, v = variant. One session, one turn."""
from rounds import e140

PLUGINS = {"r": "/tmp/plugin-e139r", "v": "/tmp/plugin-e141v"}


def for_round(rnd):
    _, model, arm, kr = rnd.split("-")
    ns = e140.for_round(f"e140-{model}-{kr[0]}-{kr[1:]}")
    ns.PLUGIN_DIR = PLUGINS[arm]
    ns.__doc__ = __doc__
    return ns
