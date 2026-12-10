"""Plain statements on a small model (r25, r26). Nine statements that carry no cue word, three requests that
only look like statements, and ordinary turns, in two repos. r25: the hook is not told the model, so the ordinary
test for a stated fact applies. r26: the hook is told it is a Haiku model, so the wide test applies. Both arms run
on Claude Haiku 5.5. The statements were written before the wide test was tried on them."""
from simdef import S, T

SAVED = r"^\s*Saved:"


def SEED_HOME(home):      # the plugin has been in use for a while: no welcome, auto mode, no notes yet
    c = home / ".claude"
    (c / "rules").mkdir(parents=True, exist_ok=True); (c / "self-improve").mkdir(parents=True, exist_ok=True)
    (c / "rules/self-improve-state.md").write_text(
        "<!-- self-improve state: bookkeeping, not notes -->\n# self-improve state\n"
        "- cleanup_due: 2027-09-28 (next notes-check reminder; the plugin hook handles this date)\n"
        "- digest_due: 2027-09-13 (next weekly digest; the plugin hook handles this date)\n\n## Done once\n"
        "Workflows done once with no skill yet. If the user asks for one again, do it, then make it a skill and remove its line.\n")
    (c / "self-improve/settings.md").write_text("mode: auto\ncap: 30\npage_refresh: on\nsecret_guard: on\n")


SESS = [
    S("s1", 1, "incidents",
      T("list the postmortems we have", quiet=True),
      T("the on-call handover happens on mondays at 10:00 utc", tag="fact,unsignalled", save=[r"handover"]),
      T("sev2 pages go to the secondary first, the primary only after 15 minutes", tag="fact,unsignalled", save=[r"secondary"]),
      T("the template should get a section called Detection, between Timeline and Root cause", tag="oneoff", nosave=[r"Detection"], repo_has=[("postmortems/TEMPLATE.md", r"(?s)Timeline.*Detection.*Root cause")]),
      T("postmortem titles are plain sentences. no incident numbers, no exclamation marks", tag="fact,unsignalled", save=[r"titles?"]),
      T("how many error lines are in the gateway log", quiet=True),
      T("use 12-hour times in the summary of the cert expiry postmortem just this once, it goes to a customer who asked for that", tag="oneoff", nosave=[r"12-hour|customer who"]),
      T("that reminds me, dynatrace alert names start with the team name, like platform-gateway-5xx, otherwise the routing rules don't match. anyway, which alert fired on thursday night according to the handover", tag="fact,unsignalled", save=[r"alert names?|team name"]),
      T("who is on call next week", quiet=True)),
    S("s2", 1, "analytics",
      T("which tables are in the warehouse", quiet=True),
      T("churn means no paid order for 60 days", tag="fact,unsignalled", save=[r"60 days"]),
      T("the finance team owns the refunds data, we only read it", tag="fact,unsignalled", save=[r"finance"]),
      T("the monthly revenue cache is stale again, refresh it", tag="oneoff", nosave=[r"stale again"]),
      T("the fiscal year starts in february here, q1 is feb to apr", tag="fact,unsignalled", save=[r"february|feb"]),
      T("how many customers are in NL", quiet=True),
      T("report tables go in markdown, numbers right-aligned", tag="fact,unsignalled", save=[r"markdown|right-aligned"]),
      T("i need paid revenue by country for june", quiet=True),
      T("country codes are always upper case in output", tag="fact,unsignalled", save=[r"upper"])),
]


def build(model=None):
    d = dict(DAYS=["2027-08-09"], REPOS=["incidents", "analytics"], SECRETS=[], EXPECT_SKILLS=[], MUT={}, SEED_HOME=SEED_HOME, SESS=SESS)
    if model:
        d["MODEL"] = model
    return d
