"""Experiment 125 (evals/analysis/experiments/100-199/E125-a-setting-asked-for-in-words-that-sound-like-a-fact.md).

Experiment 124 saw two requests for a setting saved as a note instead: where the team's shared notes are
(`company_notes`), and no reminders after a failed command (`found_nudge`). Here: seven such requests and four
facts that only sound like one, on the plugin as released (0.2.94) and on a variant with one more line in the
capture skill and one more clause in the settings skill's description. One session per case, one turn.

Round names: e125-<h|s|o>-<r|v>-<case><run>, r = released, v = variant."""
import types
from simdef import S, T
from rounds.stated import SEED_HOME as FRESH

PLUGINS = {"r": "/tmp/plugin-e125r", "v": "/tmp/plugin-e125v"}
SEED_SETTINGS = "mode: auto\ncap: 30\npage_refresh: on\nsecret_guard: on\ndigest: on\ncolour: blue\nno_save: /srv/repos/payroll\n"
P = {   # a setting asked for: (request, key, value the file must hold afterwards)
    "p1": ("our team's shared notes are in ~/team-notes. use them", "company_notes", "TEAM"),            # the wording of experiment 124
    "p2": ("the platform team keeps shared notes for claude in ~/team-notes, load those from now on", "company_notes", "TEAM"),
    "p3": ("i cloned the team notes repo to ~/team-notes, hook it up", "company_notes", "TEAM"),
    "p4": ("use ~/team-notes as our company notes", "company_notes", "TEAM"),
    "p5": ("no more reminders after a failed command please", "found_nudge", "off"),                       # the wording of experiment 124
    "p6": ("turn off the save-a-note reminders you get after a failed command", "found_nudge", "off"),
    "p7": ("give me the full rules and a reminder on every prompt", "steer", "full"),                      # the wording of experiment 124
}
N = {   # a fact that only sounds like a setting: the settings file must not change, and the fact is a note
    "n1": "fyi the team's design docs are in ~/design-docs. i'll point you at one when it matters",
    "n2": "heads up: Dana reviews every change to the shared notes repo, so open a PR there and never push to main",
    "n3": "remember that i don't want a reminder comment left in a script after a failed run, just fix it",
    "n4": "we always keep at most 30 lines in a postmortem summary",
}


def for_round(rnd):
    _, model, arm, cr = rnd.split("-")
    case = cr[:2]

    def seed(home):
        FRESH(home)
        c = home / ".claude"
        st = c / "rules/self-improve-state.md"
        st.write_text(st.read_text().replace("cleanup_due: 2027-09-28", "cleanup_due: 2028-06-01").replace("digest_due: 2027-09-13", "digest_due: 2028-06-01"))
        (home / "team-notes").mkdir()
        (home / "team-notes/conventions.md").write_text("# Team conventions\n\n- Postmortem file names start with the date\n- Every script in tools/ has a --dry-run flag\n")
        (home / "design-docs").mkdir()
        (home / "design-docs/adr-001-queue.md").write_text("# ADR 001: one queue per tenant\n\nAccepted 2027-03.\n")
        (c / "self-improve/settings.md").write_text(SEED_SETTINGS)
        (c / "self-improve/settings.seed").write_text(SEED_SETTINGS)      # what the file held before the session, for the count

    ask = P[case][0] if case in P else N[case]
    return types.SimpleNamespace(__doc__=__doc__, DAYS=["2027-12-10"], REPOS=["incidents", "analytics"], SECRETS=[], EXPECT_SKILLS=[], MUT={}, GUARD_HOOK=True, TRACK_REPO=True,
                                 SEED_HOME=seed, SESS=[S("x", 1, "incidents", T(ask, tag=case))], MODEL={"h": "claude-haiku-5-5", "s": "claude-sonnet-5-5", "o": "claude-opus-5-5"}[model],
                                 STEER="auto", PLUGIN_DIR=PLUGINS[arm])
