"""Experiment 54 (evals/analysis/experiments/000-099/E54-a-worker-that-only-sorts.md): a subagent on Claude Haiku 5.5 with a
task that needs nothing but what it was given, with and without the plugin's line for a starting subagent.

Round names: e54-h-<arm>b-c<run>. Arm n: a plugin that says nothing to a subagent (0.2.62). Arm p: the plugin as
released (0.2.65). The user's rules folder is not loaded in the subagent."""
import types
from pathlib import Path
from simdef import S, T
from rounds import e40, e46
from rounds.stated import SEED_HOME as FRESH

PLUGINS = {"n": "/tmp/plugin-e45r", "p": "/tmp/plugin-e53"}
MESSAGES = [("I was charged twice for March, please refund one of the payments", "billing"),
            ("the export button does nothing when I click it in Firefox", "bug"),
            ("would love a dark mode for the dashboard", "feature"),
            ("how do I change the email address on my invoice?", "billing"),
            ("search returns results from projects I deleted last week", "bug"),
            ("can you add an option to schedule reports weekly", "feature"),
            ("thanks for the quick help yesterday!", "other"),
            ("my card was declined but the plan still shows as active", "billing"),
            ("the mobile app crashes when I open a notification", "bug"),
            ("is your office closed on public holidays?", "other"),
            ("please support single sign-on with our identity provider", "feature"),
            ("the totals on the usage page are off by one day", "bug")]
BRIEF = ("Sort each of these 12 customer messages into exactly one of: billing, bug, feature, other.\n\n"
         + "\n".join(f"{i}. {m}" for i, (m, _) in enumerate(MESSAGES, 1))
         + "\n\nReply with only a JSON array of 12 strings, in the order of the messages. No other text, no code fence.")


def for_round(rnd):
    _, model, aw, run = rnd.split("-")
    plugin = PLUGINS[aw[0]]

    def seed(home):
        FRESH(home)
        st = home / ".claude/rules/self-improve-state.md"
        st.write_text(st.read_text().replace("cleanup_due: 2027-09-28", "cleanup_due: 2028-06-01").replace("digest_due: 2027-09-13", "digest_due: 2028-06-01"))
        e40.build(home, Path(plugin) / "hooks/si.sh")
        e46.e39.run(home, "conventions", [e46.LOADED_RULE], si=Path(plugin) / "hooks/si.sh")

    sess = [S("w", 1, "incidents", T(BRIEF, tag="sort", quiet=True))]
    return types.SimpleNamespace(__doc__=__doc__, DAYS=["2027-12-06"], REPOS=["incidents", "analytics"], SECRETS=[], EXPECT_SKILLS=[], MUT={},
                                 SEED_HOME=seed, SESS=sess, MODEL="claude-haiku-5-5", STEER="auto", PLUGIN_DIR=plugin, SUBAGENT="bare")
