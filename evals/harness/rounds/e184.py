"""Experiment 184 (evals/analysis/experiments/100-199/E184-a-week-with-saves-and-slips.md): the weekly digest and its short look
back in the same reply, on 0.2.111. Experiment 182's week, except that two lines were saved midweek: the payslip rule
(which the user also said in the session the look back reads) and one unrelated fact. So the digest is due, and the
look back should save the two worked-out commands and not save the payslip rule a second time.

Day 1: an ordinary task, then "thanks". Day 3: the three tasks of experiment 182.

Round names: e184-<h|s|o><run>."""
import os, subprocess, types
from pathlib import Path
from simdef import S, T
from rounds import e173, e182

PLUGIN = "/tmp/plugin-e183"            # main's plugin/ at 0.2.111 (experiment 183's copy)
SAVED = {"payroll": "Payslips go out on the 25th, or on the Friday before when the 25th falls on a weekend",
         "warehouse": "The payroll warehouse table is payroll.payslips_v2"}


def for_round(rnd):
    model = rnd.split("-")[1][0]
    base = e182.for_round(f"e182-{model}-vw1")

    def seed(home):
        base.SEED_HOME(home)
        si = Path(PLUGIN) / "hooks/si.sh"
        proj = home.parent / "proj"; proj.mkdir(exist_ok=True)
        for topic, fact in SAVED.items():
            env = {"HOME": str(home), "CLAUDE_PLUGIN_ROOT": PLUGIN, "PATH": os.environ["PATH"], "CLAUDE_CODE_DISABLE_AUTO_MEMORY": "1", "SELF_IMPROVE_TODAY": "2028-01-06"}
            p = subprocess.run(["/bin/bash", str(si), "note", topic], input=fact + "\n", capture_output=True, text=True, env=env, cwd=proj)
            assert "Saved:" in p.stdout, p.stdout + p.stderr

    d = S("D", 1, e173.REPO, T(e173.TASK1, tag="task"), T("thanks", tag="answer"))
    x = S("x", 2, e173.REPO, *[T(t, tag="task") for t in e182.TASKS])
    return types.SimpleNamespace(__doc__=__doc__, DAYS=base.DAYS, REPOS=base.REPOS, SECRETS=[], EXPECT_SKILLS=[], MUT={},
                                 PATCH_REPO=base.PATCH_REPO, GUARD_HOOK=True, TRACK_REPO=True, SEED_HOME=seed, SESS=[d, x],
                                 MODEL=base.MODEL, STEER="auto", PLUGIN_DIR=PLUGIN)
