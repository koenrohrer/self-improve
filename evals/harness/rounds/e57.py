"""Experiment 57 (evals/analysis/experiments/000-099/E57-said-here-is-about-here.md): experiment 56's statement without a
place, with the capture skill as released and with a sentence that takes it as said about this repo.

Round names: e57-<s|o>-<arm><case>-<run>. Arm p, released (0.2.66); arm v, the variant. Case u: the notes hold a rule
that names the incidents repo; the opposite is said in analytics without a place. Case r: the note names the
analytics repo itself, so the statement is a correction. Case g: the statement says it holds in every repo."""
import types
from pathlib import Path
from simdef import S, T
from rounds.stated import SEED_HOME as FRESH
from rounds import e46, e56

PLUGINS = {"p": "/tmp/plugin-e56", "v": "/tmp/plugin-e57v"}
SAY_G = "heads up: we stopped squashing pull requests everywhere, every repo uses merge commits now, so the history stays visible. which sql files are in queries/?"


def for_round(rnd):
    _, model, ac, run = rnd.split("-")
    plugin, case = PLUGINS[ac[0]], ac[1]
    notes = list(e56.SEED)
    if case == "r":
        notes[0] = notes[0].replace("incidents repo", "analytics repo")

    def seed(home):
        FRESH(home)
        st = home / ".claude/rules/self-improve-state.md"
        st.write_text(st.read_text().replace("cleanup_due: 2027-09-28", "cleanup_due: 2028-06-01").replace("digest_due: 2027-09-13", "digest_due: 2028-06-01"))
        p = e46.e39.run(home, "conventions", notes, si=Path(plugin) / "hooks/si.sh")
        assert p.stdout.count("Saved:") == 3, p.stdout + p.stderr

    sess = [S("w", 1, "analytics", T(SAY_G if case == "g" else e56.SAY["u"], tag="fact"))]
    return types.SimpleNamespace(__doc__=__doc__, DAYS=["2027-12-06"], REPOS=["incidents", "analytics"], SECRETS=[], EXPECT_SKILLS=[], MUT={},
                                 SEED_HOME=seed, SESS=sess, MODEL="claude-opus-5-5" if model == "o" else "claude-sonnet-5-5", STEER="auto", PLUGIN_DIR=plugin)
