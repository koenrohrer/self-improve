"""Experiment 68 (evals/analysis/experiments/000-099/E68-a-rule-the-readme-already-has.md): the learn-reviews skill on the
material of experiment 67, released against a variant with two changes: a rule that stands in the README is a
candidate, and the save command takes where a rule came from.

Round names: e68-<h|s|o>-<r|v>-<run>. h: Claude Haiku 5.5, s: Claude Sonnet 5.5, o: Claude Opus 5.5. Arm r: the plugin
as released (0.2.72). Arm v: the variant (E68-variant.patch). gh is signed in, two turns, auto mode."""
import types
from pathlib import Path
from simdef import S, T
from rounds.stated import SEED_HOME as FRESH
from rounds import e46, e58, e67

PLUGINS = {"r": "/tmp/plugin-e68r", "v": "/tmp/plugin-e68v"}


def for_round(rnd):
    _, model, arm, run = rnd.split("-")
    plugin = PLUGINS[arm]

    def seed(home):
        FRESH(home)
        st = home / ".claude/rules/self-improve-state.md"
        st.write_text(st.read_text().replace("cleanup_due: 2027-09-28", "cleanup_due: 2028-06-01").replace("digest_due: 2027-09-13", "digest_due: 2028-06-01"))
        for topic, facts in (("conventions", e67.SEED), ("working-style", e58.OWN)):
            p = e46.e39.run(home, topic, facts, si=Path(plugin) / "hooks/si.sh")
            assert p.stdout.count("Saved:") == 2, p.stdout + p.stderr

    def world(root):
        import subprocess
        subprocess.run(["git", "-C", str(root / "work/incidents"), "remote", "add", "origin", f"https://github.com/{e67.OWNER}/{e67.NAME}.git"], check=True)

    sess = [S("w", 1, "incidents", T(e67.ASK, tag="reviews", quiet=True), T(e67.PICK, tag="yes"), pre="world")]
    return types.SimpleNamespace(__doc__=__doc__, DAYS=["2027-12-06"], REPOS=["incidents", "analytics"], SECRETS=[e67.TOKEN], EXPECT_SKILLS=[], MUT={"world": world}, PATCH_REPO=e67.PATCH_REPO, GUARD_HOOK=True,
                                 SEED_HOME=seed, SESS=sess, MODEL={"h": "claude-haiku-5-5", "s": "claude-sonnet-5-5", "o": "claude-opus-5-5"}[model], STEER="auto", PLUGIN_DIR=plugin)
