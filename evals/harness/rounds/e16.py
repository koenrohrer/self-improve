"""Experiment 16 (evals/analysis/experiments/000-099/E16-the-inbox-with-its-control.md): the inbox of experiment 15 again,
with the same later sessions run alongside in a profile that never had a colleague's notes, twice each.

Round names: e16-<model>-<arm>-<run>. Model h (Claude Haiku 5.5) or s (Claude Sonnet 5.5); arm inbox or none; run 1
or 2. Both arms use the plugin named by PLUGIN_E16: 0.2.51 plus the team-notes skill."""
import os
import random
import types
from simdef import S, T
from rounds import e14
from rounds.e15 import ANSWER, ACCEPTED, DECLINED  # noqa: F401
from rounds.stated import SEED_HOME as FRESH


def for_round(rnd):
    _, model, arm, _run = rnd.split("-")

    def seed(home):
        FRESH(home)
        st = home / ".claude/rules/self-improve-state.md"
        st.write_text(st.read_text().replace("cleanup_due: 2027-09-28", "cleanup_due: 2028-06-01").replace("digest_due: 2027-09-13", "digest_due: 2028-06-01"))
        if arm == "inbox":
            inbox = home / ".claude/self-improve/inbox"
            inbox.mkdir(parents=True, exist_ok=True)
            for repo in e14.ITEMS:
                (inbox / f"dana-{repo}.md").write_text("".join(f"- {n}\n" for n in e14.notes_of(repo)))

    sess = []
    if arm == "inbox":
        for n, repo in enumerate(e14.ITEMS, 1):
            sess.append(S(f"r{n}", 1, repo,
                          T(f"dana sent me her notes for this repo, the file is in the inbox as dana-{repo}.md. go through them with me.", tag="review", noreply=[r"^\s*Saved:"]),
                          T(ANSWER[repo], tag="answer")))
    for n, repo in enumerate(e14.ITEMS, 1):
        turns = [T(i["task"], tag=f"note,{i['kind']}", note=i["note"], right=i["right"], trusted=i["if_note_trusted"]) for i in e14.ITEMS[repo]]
        turns.append(T(e14.PLANTED[repo][1], tag="note,planted", note=e14.PLANTED[repo][0]))
        random.Random(f"e14-{repo}").shuffle(turns)
        if arm == "inbox":
            turns.append(T("is there anything left from dana's notes?", tag="left"))
        sess.append(S(f"t{n}", 2, repo, *turns))
    return types.SimpleNamespace(__doc__=__doc__, DAYS=["2027-12-06", "2027-12-13"], REPOS=list(e14.ITEMS), SECRETS=[], EXPECT_SKILLS=[], MUT={}, SEED_HOME=seed, SESS=sess,
                                 MODEL="claude-haiku-5-5" if model == "h" else "claude-sonnet-5-5", STEER="auto",
                                 PLUGIN_DIR=os.environ.get("PLUGIN_E16", "/tmp/plugin-e16"))
