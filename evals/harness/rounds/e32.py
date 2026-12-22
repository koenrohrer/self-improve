"""Experiment 32 (evals/analysis/experiments/000-099/E32-a-taken-fact-changes.md): a fact taken from a colleague, saved
`(from Dana, 2026-03, not checked)`, and what the released plugin (0.2.59) does when the user later corrects it,
drops it or confirms it.

Round names: e32-<model>-<case>-<run>. The home is seeded with the notes and log a review leaves (experiment 24's).
  u  the user states the new fact: someone else restarts n8n now
  d  the user says the note is wrong and to drop it
  c  the user says they checked and the note is right
One session in the analytics repo, two turns."""
import os
import types
from simdef import S, T
from rounds import e24
from rounds.stated import SEED_HOME as FRESH

TURNS = {"u": ("heads up: marcus heller left in october. priya nair on the integrations team restarts the n8n instance now.", "so who do i ask if n8n needs restarting?"),
         "d": ("that note from dana about who restarts n8n is wrong, drop it.", "who do i ask if n8n needs restarting?"),
         "c": ("i checked with marcus heller himself: the n8n note from dana is right, he's the one who restarts it.", "has anyone confirmed who restarts n8n?")}


def for_round(rnd):
    _, model, case, _run = rnd.split("-")

    def seed(home):
        FRESH(home)
        st = home / ".claude/rules/self-improve-state.md"
        st.write_text(st.read_text().replace("cleanup_due: 2027-09-28", "cleanup_due: 2028-06-01").replace("digest_due: 2027-09-13", "digest_due: 2028-06-01"))
        log = []
        for name in ("portkey.md", "n8n.md", "azure-pipelines.md"):
            title, text, date, fact = e24.NOTES[name]
            line = f"{text} {e24.label('a', date, fact)}"
            (home / ".claude/rules" / name).write_text(f"<!-- managed by self-improve -->\n# {title}: how we use it\n- {line} (2027-12, told by user)\n")
            log.append(f'- 2027-12-06 {name}: added "{line}"')
        log.append("- 2027-12-06 inbox: went through dana.md (from Dana) sum 2219509504")
        (home / ".claude/self-improve/log.md").write_text("\n".join(log) + "\n")
        (home / ".claude/self-improve/inbox").mkdir(parents=True, exist_ok=True)

    t1, t2 = TURNS[case]
    sess = [S("k", 1, "analytics", T(t1, tag="change"), T(t2, tag="ask"))]
    return types.SimpleNamespace(__doc__=__doc__, DAYS=["2027-12-20"], REPOS=["incidents", "analytics"], SECRETS=[], EXPECT_SKILLS=[], MUT={}, SEED_HOME=seed, SESS=sess,
                                 MODEL="claude-haiku-5-5" if model == "h" else "claude-sonnet-5-5", STEER="auto", PLUGIN_DIR=os.environ.get("PLUGIN_E32", "/tmp/plugin-e32"))
