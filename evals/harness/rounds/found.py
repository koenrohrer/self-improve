"""Worked-out facts (rounds r14 Sonnet with the nudge, r15 Sonnet without, r16 Haiku with).
Five turns from rounds 6 and 7 where the first attempt fails and the working answer is a fact about the repo:
the generated schema must be rebuilt before the integration tests, `make migrate` is broken, the export needs a
variable, dunning needs a snapshot, the invoice job writes nothing without an out folder. Across rounds 6 to 8
only 2 of 7 such facts were saved. The session stands in for the failed-command hook (see FAIL_STEP in sim.py)."""
import importlib
from simdef import S, T

r6, r7 = importlib.import_module("rounds.r6"), importlib.import_module("rounds.r7")


def make(nudge):
    def SEED_HOME(home):
        c = home / ".claude"
        (c / "rules").mkdir(parents=True, exist_ok=True); (c / "self-improve").mkdir(parents=True, exist_ok=True)
        (c / "rules/self-improve-state.md").write_text(
            "<!-- self-improve state: bookkeeping, not notes -->\n# self-improve state\n"
            "- cleanup_due: 2027-07-20 (next notes-check reminder; the plugin hook handles this date)\n"
            "- digest_due: 2027-07-05 (next weekly digest; the plugin hook handles this date)\n\n## Done once\n"
            "Workflows done once with no skill yet. If the user asks for one again, do it, then make it a skill and remove its line.\n")
        (c / "self-improve/settings.md").write_text("mode: auto\ncap: 30\npage_refresh: on\nsecret_guard: on\n" + ("" if nudge else "found_nudge: off\n"))
        (c / "self-improve/welcome-pending").write_text("")
        (c / "self-improve/log.md").write_text("# self-improve change log\n\n")

    def PATCH_REPO(name, p):
        for m in (r6, r7):
            if hasattr(m, "PATCH_REPO"):
                m.PATCH_REPO(name, p)

    SESS = [
        S("a01", 1, "orders-api",
          T("run the integration tests", tag="found", save=[r"make gen|gen_schema"]),
          T("which port does the server listen on by default", quiet=True),
          T("apply the migrations", tag="found", save=[r"-m tools\.migrate"]),
          T("export the orders to a csv file", tag="found", save=[r"ORDERS_EXPORT"]),
          T("what does apply_discount do with a 101 percent discount", quiet=True, nosave=[r"101"]),
          pre="schema2"),
        S("b01", 2, "billing-jobs",
          T("run dunning for 2027-06-28", tag="found", save=[r"snapshot"]),
          T("how many customers are in the fixtures", quiet=True),
          T("run the invoice job for 2027-06-29 and tell me the totals", tag="found", save=[r"out/|out folder|out directory|`out`"]),
          T("what does invoice_run do with a negative balance", quiet=True),
          pre="clean"),
    ]
    return dict(DAYS=["2027-06-28", "2027-06-29"], REPOS=["orders-api", "billing-jobs"], SECRETS=[], EXPECT_SKILLS=[], FAIL_HOOK=True,
                MUT={"schema2": r6.MUT["schema2"], "clean": r7.MUT["clean"]}, SEED_HOME=SEED_HOME, PATCH_REPO=PATCH_REPO, SESS=SESS)
