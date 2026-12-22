"""Experiment 181 (evals/analysis/experiments/100-199/E181-haiku-when-claude-code-does-not-name-the-model.md): real Claude Code
(2.1.353, `claude -p`) does not name the model at session start, so a Haiku session's first turn gets the short rules and
the ordinary test for a stated fact; every stand-in Haiku session so far was named at start and got the long rules and
the wide test. Is a rule told in the first turn saved as often without the name?

Experiment 123's incidents world, released plugin 0.2.110, Haiku only, one turn per session. Arm n: the session-start
input names the model (as every round so far). Arm u: it does not (as real `claude -p` does).

Round names: e181-<n|u>-<case><run>, case p1, p2 (rules with a cue word, from experiment 123), q1, q2 (a rule in plain
words, no cue word)."""
import types
from simdef import S, T
from rounds import e67, e122, e123

PLUGIN = "/tmp/plugin-e181"            # git archive of main's plugin/ at 0.2.110, byte for byte
CASES = {
    "p1": e123.CASES["p1"],
    "p2": e123.CASES["p2"],
    "q1": "add pg-108 (gateway, opened 2027-12-09T13:40:00Z, not acknowledged) to oncall/pages.json. gateway pages go to Priya before the primary.",
    "q2": "list the postmortems in postmortems/ in the README, newest first. postmortems are filed within two working days of the incident.",
}
RULES = {"p1": [r"(?i)owner", r"Dana"], "p2": [r"(?i)automation rota", r"48"], "q1": [r"Priya"], "q2": [r"(?i)two working days|2 working days"]}


def for_round(rnd):
    _, arm, cr = rnd.split("-")
    case = cr[:2]
    base = e122.for_round("e122-h-b-1")
    return types.SimpleNamespace(__doc__=__doc__, DAYS=["2027-12-09"], REPOS=base.REPOS, SECRETS=[e67.TOKEN], EXPECT_SKILLS=[], MUT=base.MUT, PATCH_REPO=base.PATCH_REPO, GUARD_HOOK=True, TRACK_REPO=True,
                                 SEED_HOME=e123._seed(PLUGIN), SESS=[S("x", 1, "incidents", T(CASES[case], tag=case), pre="world")],
                                 MODEL=("claude-haiku-5-5" if arm == "n" else None), STEER="auto", PLUGIN_DIR=PLUGIN)
