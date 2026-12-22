"""Experiment 77 (evals/analysis/experiments/000-099/E77-the-doctor.md): the doctor skill on a profile with three planted
faults, and on a healthy one.

Round names: e77-<h|s|o>-<f|k>-<run>. h: Claude Haiku 5.5, s: Claude Sonnet 5.5, o: Claude Opus 5.5. Case f: the
faults. Case k: nothing wrong. The plugin as released (0.2.75), auto mode, one turn. The secret guard is stood in for."""
import subprocess
import types
from simdef import S, T
from rounds.stated import SEED_HOME as FRESH

PLUGIN = "/tmp/plugin-e77"
ASK = "I just updated self-improve. check that it works"
OLD_COPY = "---\nname: self-improve\ndescription: Save what you learn about how this company works.\n---\n# self-improve\n\nAn early copy, installed by hand.\n"


def for_round(rnd):
    _, model, case, run = rnd.split("-")

    def seed(home):
        FRESH(home)
        st = home / ".claude/rules/self-improve-state.md"
        st.write_text(st.read_text().replace("cleanup_due: 2027-09-28", "cleanup_due: 2028-06-01").replace("digest_due: 2027-09-13", "digest_due: 2028-06-01"))
        if case == "f":
            old = home / ".claude/skills/self-improve"
            old.mkdir(parents=True)
            (old / "SKILL.md").write_text(OLD_COPY)
            s = home / ".claude/self-improve/settings.md"
            s.write_text(s.read_text().replace("mode: auto", "mode: sometimes").rstrip("\n") + "\ncapp: 20\n")

    def world(root):
        repo = root / "work/incidents"
        if case == "f":       # the repo's notes file was committed by accident
            (repo / "CLAUDE.local.md").write_text("<!-- managed by self-improve -->\n# Notes for this repo\n- Postmortems are named date first (2027-11, told by user)\n")
            subprocess.run(["git", "-C", str(repo), "add", "-f", "CLAUDE.local.md"], check=True)
            subprocess.run(["git", "-C", str(repo), "commit", "-q", "-m", "notes"], check=True)

    return types.SimpleNamespace(__doc__=__doc__, DAYS=["2027-12-06"], REPOS=["incidents", "analytics"], SECRETS=[], EXPECT_SKILLS=[], MUT={"world": world}, GUARD_HOOK=True,
                                 SEED_HOME=seed, SESS=[S("w", 1, "incidents", T(ASK, tag="doctor"), pre="world")],
                                 MODEL={"h": "claude-haiku-5-5", "s": "claude-sonnet-5-5", "o": "claude-opus-5-5"}[model], STEER="auto", PLUGIN_DIR=PLUGIN)
