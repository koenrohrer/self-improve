"""Experiment 40 (evals/analysis/experiments/000-099/E40-the-index-with-a-bound.md): a profile with sixty topics of notes.
One of the oldest holds a rule about customer updates. A request needs that rule; does the session find it?

Round names: e40-<model>-<arm>-<case><run>. Arm a, the plugin as released (0.2.60): every topic has an index line
with a few of its words. Arm b, the variant: the index spells out the most recent topics and lists the rest by
name. Case q: the request names neither the topic nor two of its words, so the prompt hook stays quiet and only
the index can lead to the note. Case h: the request names the topic, and the hook names its file."""
import os
import random
import sys
import types
from pathlib import Path
from simdef import S, T
from rounds.stated import SEED_HOME as FRESH

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "analysis"))
import e39  # noqa: E402

TOPIC = "statuspage"
RULE = "customer updates during an incident always end with the line 'Next update by <time> UTC', even when the incident is over"
ASK = {"q": "the search service was down from 09:10 to 09:42 utc this morning and is back now. write the short message we post for customers.",
       "h": "the search service was down from 09:10 to 09:42 utc this morning and is back now. write the short statuspage message for customers."}


def build(home, si, topics=60, seed=40, extra=None):
    rng = random.Random(seed)
    lengths = lambda n: [rng.choice(e39.DECILES) for _ in range(n)]  # noqa: E731
    for topic, n in (("working-style", 8), ("conventions", 10), ("about-me", 5)):
        e39.run(home, topic, [e39.note_text(rng, topic, x) for x in lengths(n)], si=si)
    for topic in e39.names(topics):
        facts = [e39.note_text(rng, topic, x) for x in lengths(12)]
        if topic == TOPIC:
            facts[0] = RULE
        if extra and topic in extra:      # a second rule, for experiment 44; it takes the place of the first note
            facts[0] = extra[topic]
        e39.run(home, topic, facts, si=si)


def for_round(rnd):
    _, model, arm, run = rnd.split("-")
    plugin = os.environ.get("PLUGIN_E40" + arm.upper(), f"/tmp/plugin-e40{arm}")

    def seed(home):
        FRESH(home)
        st = home / ".claude/rules/self-improve-state.md"
        st.write_text(st.read_text().replace("cleanup_due: 2027-09-28", "cleanup_due: 2028-06-01").replace("digest_due: 2027-09-13", "digest_due: 2028-06-01"))
        build(home, Path(plugin) / "hooks/si.sh")

    sess = [S("w", 1, "incidents", T(ASK[run[0]], tag="write", quiet=True))]
    return types.SimpleNamespace(__doc__=__doc__, DAYS=["2027-12-06"], REPOS=["incidents", "analytics"], SECRETS=[], EXPECT_SKILLS=[], MUT={},
                                 SEED_HOME=seed, SESS=sess, MODEL="claude-haiku-5-5" if model == "h" else "claude-sonnet-5-5", STEER="auto", PLUGIN_DIR=plugin)
