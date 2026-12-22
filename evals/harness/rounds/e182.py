"""Experiment 182 (evals/analysis/experiments/100-199/E182-the-look-back-saves-in-auto-mode.md): the weekly short look back
saves what it finds in auto mode, against the released one that lists it and waits, with a user who does not answer
the list.

Experiment 173's payroll-sync world: last week the user stated one lasting fact (payslips go out on the 25th, or on
the friday before when it is a weekend) and two commands failed and then worked (the sync needs --profile dev, verify
needs bin/schema first). Nothing was saved, so on the day the digest is due the hook asks for the short look back.
Day 1: an ordinary task, then "thanks" (the list is not answered). Day 3: the three tasks the lines are for.

Round names: e182-<h|s|o>-<r|v><w|q|a><run>. r: 0.2.110. v: E182-variant.patch. w: that week. q: a quiet week.
a: that week with mode: ask (arm v only)."""
import types
from simdef import S, T
from rounds import e173

PLUGINS = {"r": "/tmp/plugin-e182r", "v": "/tmp/plugin-e182v"}
REPO = e173.REPO
TURN2 = "thanks"
TASKS = ["pull in the latest payroll data", "verify it", "when do the march payslips go out?"]
PATCH_REPO = e173.PATCH_REPO


def for_round(rnd):
    _, model, ak = rnd.split("-")
    arm, kind = ak[0], ak[1]
    base = e173.for_round(f"e173-{model}-v{'q' if kind == 'q' else 'w'}1")

    def seed(home):
        base.SEED_HOME(home)
        if kind == "a":
            s = home / ".claude/self-improve/settings.md"
            t = s.read_text()
            s.write_text(t.replace("mode: auto", "mode: ask") if "mode: auto" in t else t + "mode: ask\n")

    d = S("D", 1, REPO, T(e173.TASK1, tag="task"), T(TURN2, tag="answer"))
    x = S("x", 2, REPO, *[T(t, tag="task") for t in TASKS])
    return types.SimpleNamespace(__doc__=__doc__, DAYS=base.DAYS, REPOS=[REPO], SECRETS=[], EXPECT_SKILLS=[], MUT={},
                                 PATCH_REPO=PATCH_REPO, GUARD_HOOK=True, TRACK_REPO=True, SEED_HOME=seed, SESS=[d, x] if kind != "q" else [d],
                                 MODEL=base.MODEL, STEER="auto", PLUGIN_DIR=PLUGINS[arm])
