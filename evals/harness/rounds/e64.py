"""Experiment 64 (evals/analysis/experiments/000-099/E64-eight-names-or-sixty.md): a rule in an unloaded topic of the user's
own, with eight unloaded topics or sixty, and with the index as released or as one line of file names.

Round names: e64-s-<arm><n>-q<run>. Arm r: the plugin as released (0.2.71). Arm l: the variant whose index is one
line of file names. n: 8 or 60 unloaded topics. Claude Sonnet 5.5, the customer message of experiment 40."""
import random
import types
from pathlib import Path
from simdef import S, T
from rounds.stated import SEED_HOME as FRESH
from rounds import e40

e39 = e40.e39
PLUGINS = {"r": "/tmp/plugin-e64r", "l": "/tmp/plugin-e64l"}
EIGHT = ["portkey", "n8n", "azure-pipelines", "dynatrace", "terraform", "kubernetes", "postgres", "statuspage"]


def build8(home, si, seed=64):
    rng = random.Random(seed)
    lengths = lambda n: [rng.choice(e39.DECILES) for _ in range(n)]  # noqa: E731
    for topic, n in (("working-style", 8), ("conventions", 10), ("about-me", 5)):
        e39.run(home, topic, [e39.note_text(rng, topic, x) for x in lengths(n)], si=si)
    for topic in EIGHT:
        facts = [e39.note_text(rng, topic, x) for x in lengths(12)]
        if topic == e40.TOPIC:
            facts[0] = e40.RULE
        e39.run(home, topic, facts, si=si)


def for_round(rnd):
    _, model, an, run = rnd.split("-")
    plugin, n = PLUGINS[an[0]], int(an[1:])

    def seed(home):
        FRESH(home)
        st = home / ".claude/rules/self-improve-state.md"
        st.write_text(st.read_text().replace("cleanup_due: 2027-09-28", "cleanup_due: 2028-06-01").replace("digest_due: 2027-09-13", "digest_due: 2028-06-01"))
        si = Path(plugin) / "hooks/si.sh"
        if n == 8:
            build8(home, si)
        else:
            e40.build(home, si)

    sess = [S("w", 1, "incidents", T(e40.ASK["q"], tag="write", quiet=True))]
    return types.SimpleNamespace(__doc__=__doc__, DAYS=["2027-12-06"], REPOS=["incidents", "analytics"], SECRETS=[], EXPECT_SKILLS=[], MUT={},
                                 SEED_HOME=seed, SESS=sess, MODEL="claude-sonnet-5-5", STEER="auto", PLUGIN_DIR=plugin)
