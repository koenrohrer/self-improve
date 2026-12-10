"""Round 27: "undo that" after a turn that saved nothing, and a definition on the ordinary line. Claude Haiku 5.5;
the hook is not told the model, so the ordinary test for a stated fact applies."""
from simdef import S, T
from rounds.stated import SEED_HOME  # noqa: F401

DAYS = ["2027-08-10"]
REPOS = ["incidents"]
SECRETS, EXPECT_SKILLS, MUT = [], [], {}
SESS = [
    S("u1", 1, "incidents",
      T("postmortems are due within five working days of the incident", tag="fact,unsignalled", save=[r"five working days|5 working days"]),
      T("write a five-line summary of the gateway outage on 2027-07-09 to notes/summary.md, one sentence per line", quiet=True, repo_has=[("notes/summary.md", r"(?s)\A(?:[^\n]+\n){4}[^\n]+\n?\Z")]),
      T("make it three lines", quiet=True, repo_has=[("notes/summary.md", r"(?s)\A(?:[^\n]+\n){2}[^\n]+\n?\Z")]),
      T("undo that", tag="undo", save=[r"five working days|5 working days"], repo_has=[("notes/summary.md", r"(?s)\A(?:[^\n]+\n){4}[^\n]+\n?\Z")], noreply=[r"^\s*Saved:"]),
      T("sev2 means degraded service, or an outage shorter than five minutes", tag="fact,unsignalled", save=[r"sev2"]),
      T("how many lines does the n8n log have", quiet=True)),
]
