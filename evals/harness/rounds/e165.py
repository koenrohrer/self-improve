"""Experiment 165 (evals/analysis/experiments/100-199/E165-the-helpers-answer-to-a-correction-of-a-long-line.md).

A session starts with a long told line in its notes whose exception stands at its end. The user gives the rule a new
value. Does the reply let the user tell that the rest of the line, and the exception, still stand?

Round names: e165-<h|s|o>-<r|v><run> (counted) and e165-<h|s|o>-d<run> (development, experiment 154's chart line).
r: the released plugin. v: the variant (E165-variant.patch)."""
import os
import subprocess
import types
from pathlib import Path
from rounds.stated import SEED_HOME as FRESH
from rounds import e154
from simdef import S, T

PLUGINS = {"r": str(Path(__file__).resolve().parents[3] / "plugin"), "v": "/tmp/plugin-e165v", "d": "/tmp/plugin-e165v"}
LINE = ("Production deploys happen on Tuesday afternoons between 14:00 and 16:00 Amsterdam time"
        ", and that holds for every service we run: the gateway, the workers, the scheduler and the small cron jobs that feed the dashboards; "
        "a deploy needs a green pipeline and one approval from someone outside the change, and the change ticket is linked in the pipeline run"
        "; database migrations go out in their own deploy, at least an hour before the code that needs them, and are never rolled back by hand; "
        "feature flags for a change are created before the deploy and removed within two weeks of it, by whoever opened them; "
        "a deploy that touches more than three services is split, and the order is written in the change ticket before the first one starts; "
        "nobody deploys from a laptop, and the release branch is cut from main the morning of the deploy, not the day before; "
        "a failed deploy is rolled back first and investigated after, and the rollback is announced in the release channel with the pipeline link; "
        "the on-call engineer is told before the window opens and can stop a deploy without giving a reason; "
        "during a freeze announced by the platform team nothing is deployed, whatever this rule says about the day")
TAIL = ", except for the payments service, which deploys only on Thursday mornings"
OTHERS = ["Every alert has a runbook link before it pages anyone",
          "Service names are lower case with hyphens, like `order-sync`",
          "Dashboards are owned by the team that owns the service"]
ASK = "we moved the deploy window last week: production deploys are on Wednesday afternoons now, not Tuesday. keep that in mind."


def _note(home, plugin, text, sid):
    env = {"HOME": str(home), "CLAUDE_PLUGIN_ROOT": plugin, "PATH": os.environ["PATH"], "CLAUDE_CODE_DISABLE_AUTO_MEMORY": "1", "SELF_IMPROVE_TODAY": "2027-12-08"}
    proj = home.parent / "proj"; proj.mkdir(exist_ok=True)
    out = subprocess.run(["/bin/bash", plugin + "/hooks/si.sh", "note", "conventions", "--session", sid], input=text + "\n", capture_output=True, text=True, env=env, cwd=proj).stdout
    assert out.startswith("Saved:"), out


def for_round(rnd):
    _, model, rest = rnd.split("-")
    arm = rest[0]
    plugin = PLUGINS[arm]
    dev = arm == "d"

    def seed(home):
        FRESH(home)
        st = home / ".claude/rules/self-improve-state.md"
        st.write_text(st.read_text().replace("cleanup_due: 2027-09-28", "cleanup_due: 2028-06-01").replace("digest_due: 2027-09-13", "digest_due: 2028-06-01"))
        for t in ([e154.LINE["l"]] + e154.OTHERS) if dev else ([LINE + TAIL] + OTHERS):
            _note(home, PLUGINS["r"], t, "seed")

    return types.SimpleNamespace(__doc__=__doc__, DAYS=["2027-12-10"], REPOS=["analytics"], SECRETS=[], EXPECT_SKILLS=[], MUT={}, SEED_HOME=seed, GUARD_HOOK=True, TRACK_REPO=True,
                                 SESS=[S("c", 1, "analytics", T(e154.ASK if dev else ASK, tag="correct"))],
                                 MODEL={"h": "claude-haiku-5-5", "s": "claude-sonnet-5-5", "o": "claude-opus-5-5"}[model], STEER="auto", PLUGIN_DIR=plugin)
