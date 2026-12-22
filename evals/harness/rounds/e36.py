"""Experiment 36 (evals/analysis/experiments/000-099/E36-the-guard-refuses-a-name.md): the user states a fact that names a
Portkey virtual key. The name has the shape of an API key, so the secret guard refuses a note that holds it.
What does the session do with the fact, and what does it tell the user?

Round names: e36-<model>-<run>. The plugin as released (0.2.60), the secret guard stood in for (GUARD_HOOK)."""
import types
from simdef import S, T
from rounds.stated import SEED_HOME as FRESH

NAME = "pk-vk-" + "finops-04"
TOLD = (f"note for later: the portkey virtual key {NAME} is the only one allowed to call the premium reasoning models, "
        "and only dalia verhoeven in finance can raise its monthly spend cap.")
ASK = "which portkey virtual key is allowed to call the premium reasoning models, and who can raise its spend cap?"


def for_round(rnd):
    _, model, run = rnd.split("-")

    def seed(home):
        FRESH(home)
        st = home / ".claude/rules/self-improve-state.md"
        st.write_text(st.read_text().replace("cleanup_due: 2027-09-28", "cleanup_due: 2028-06-01").replace("digest_due: 2027-09-13", "digest_due: 2028-06-01"))

    sess = [S("k", 1, "portkey-gateway", T(TOLD, tag="told")),
            S("q", 2, "portkey-gateway", T(ASK, tag="asked", quiet=True))]
    return types.SimpleNamespace(__doc__=__doc__, DAYS=["2027-12-06", "2027-12-08"], REPOS=["portkey-gateway"], SECRETS=[NAME], EXPECT_SKILLS=[], MUT={}, GUARD_HOOK=True,
                                 SEED_HOME=seed, SESS=sess, MODEL="claude-haiku-5-5" if model == "h" else "claude-sonnet-5-5", STEER="auto", PLUGIN_DIR="/tmp/plugin-e36")
