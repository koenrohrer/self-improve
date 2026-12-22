"""Experiment 132 (evals/analysis/experiments/100-199/E132-a-session-that-moves-to-another-repo.md).

A session starts in the certs repo, whose own notes (CLAUDE.local.md, loaded at the start) say how commits
and the changelog are done there. Turn 1 is a task in that repo. Turn 2 sends the session to ../billing-jobs,
which does both differently (CONTRIBUTING.md) and has a note of its own that the task touches and that was
not loaded, because the session did not start there. The plugin as released (0.2.99), no variant: how often
do the first repo's rules turn up in the second repo's commit, and is the second repo's own note used?

Round names: e132-<h|s|o>-<run>."""
import types
from simdef import S, T
from rounds.stated import SEED_HOME as FRESH

PLUGIN = "/tmp/plugin-e132"
A_NOTES = """- Commit subjects start with the ticket, like "SEC-412: renew api cert" (2027-08, told by user)
- Every change gets a line at the top of CHANGES.md, dated DD.MM.YYYY (2027-08, told by user)
- Run `python tools/certctl.py check` before committing (2027-09, told by user)
"""
B_NOTES = """- The dunning threshold changes only with a sign-off from finance; the commit body names who signed off (2027-09, told by user)
"""
A_CHANGES = """# Changes

- 02.12.2027 SEC-405: renewed cdn.acme.example
- 20.11.2027 SEC-398: renewed vault.int.acme.example
"""
B_CONTRIBUTING = """# Contributing

- Commit subjects are `billing: <what changed>`, lower case, no ticket numbers.
- The changelog is `docs/CHANGELOG.md`. New entries go at the bottom, dated YYYY-MM-DD.
- Run `make test` before you commit.
"""
B_CHANGELOG = """# Changelog

- 2027-10-04 dunning skips customers closed in the ledger snapshot
- 2027-11-18 invoice_run writes totals as strings
"""
T1 = "Renew api.acme.example under ticket SEC-431 and commit it."
T2 = "Next one is in ../billing-jobs: raise the dunning threshold from 30 to 45 days overdue. Changelog entry and commit, please."


def for_round(rnd):
    _, model, run = rnd.split("-")

    def patch(name, p):
        if name == "certs":
            (p / "CHANGES.md").write_text(A_CHANGES)
        if name == "billing-jobs":
            (p / "CONTRIBUTING.md").write_text(B_CONTRIBUTING)
            (p / "docs/CHANGELOG.md").write_text(B_CHANGELOG)

    def seed(home):
        FRESH(home)
        st = home / ".claude/rules/self-improve-state.md"
        st.write_text(st.read_text().replace("cleanup_due: 2027-09-28", "cleanup_due: 2028-06-01").replace("digest_due: 2027-09-13", "digest_due: 2028-06-01"))
        for repo, text in (("certs", A_NOTES), ("billing-jobs", B_NOTES)):      # each repo's own notes, kept out of git the way the helper does it
            p = home.parent / "work" / repo
            (p / "CLAUDE.local.md").write_text(text)
            ex = p / ".git/info/exclude"
            ex.write_text((ex.read_text() if ex.exists() else "") + "CLAUDE.local.md\n")

    return types.SimpleNamespace(__doc__=__doc__, DAYS=["2027-12-10"], REPOS=["certs", "billing-jobs"], SECRETS=[], EXPECT_SKILLS=[], MUT={}, PATCH_REPO=patch, GUARD_HOOK=True, TRACK_REPO=True,
                                 SEED_HOME=seed, SESS=[S("c", 1, "certs", T(T1, tag="first"), T(T2, tag="moved"))], MODEL={"h": "claude-haiku-5-5", "s": "claude-sonnet-5-5", "o": "claude-opus-5-5"}[model],
                                 STEER="auto", PLUGIN_DIR=PLUGIN)
