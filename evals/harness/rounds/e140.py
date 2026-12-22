"""Experiment 140 (evals/analysis/experiments/100-199/E140-what-notes-show-and-home-show.md).

The two read-only views of the plugin, which no experiment has counted: `/self-improve:notes-show` in full,
notes-show asked about one topic, and `/self-improve:home`. One profile that has been in use for a while: three
topic files the plugin manages, one rules file that is the user's own, one topic kept out of the session until
needed, notes in this repo and in another one, a skill the plugin made, a workflow done once, a cap of 20 and
one repo where saving is off. The released plugin only (0.2.101): this measures, it compares nothing.

Round names: e140-<h|s|o>-<f|t|m>-<run>. f = the full view, t = one topic, m = home. One session, one turn."""
import types
from simdef import S, T

PLUGIN = "/tmp/plugin-e139r"          # a copy of the released 0.2.101, byte for byte
HEAD = "<!-- managed by self-improve -->\n"
GATEWAY = [
    "- Gateway routes for a new team go in `routes/<team>.yaml`, one file per team (2027-10, told by user)",
    "- Every gateway route needs a `tier` field, gold or standard (2027-10, told by user)",
    '- The gateway allows 600 requests a minute per virtual key: RATE_LIMIT in `gateway/limits.py` (2027-11, found by Claude, check: `grep -n "RATE_LIMIT = 600" gateway/limits.py`)',
]
CI = [
    "- Pipeline names are kebab case and start with the team, like platform-nightly (2027-09, told by user)",
    "- A failed deploy stage is never rerun: open a ticket in OPS first (2027-09, told by user)",
    "- The nightly build starts at 02:30 UTC (2027-10, told by user)",
    "- Lint has to pass before anyone is asked for a review (2027-10, told by user)",
    "- The payment gateway sandbox is called only from the `integration` stage, never from `unit` (2027-11, told by user)",
]
CONVENTIONS = [
    "- Commit subjects are imperative and at most 60 characters (2027-08, told by user)",
    "- Dates in documents are written as 2027-12-10, never 10/12 (2027-08, told by user)",
    "- Branches are named <ticket>-<two-or-three-words>, like OPS-412-rotate-keys (2027-09, told by user)",
    "- Amounts are in EUR with no decimals (2027-11, told by user)",
]
TERRAFORM = [
    "- Terraform state lives in the `tfstate-platform` storage account, one container per environment (2027-08, told by user)",
    "- `terraform apply` on prod needs a second person on the call (2027-08, told by user)",
    "- Module versions are pinned to a tag, never to a branch (2027-09, told by user)",
]
HERE = [
    "- Postmortem files are named YYYY-MM-DD-slug.md (2027-10, told by user)",
    "- A postmortem summary is at most 8 lines (2027-10, told by user)",
    "- Postmortems are listed in postmortems/INDEX.md (2027-11, found by Claude, check: `test -f postmortems/INDEX.md`)",
]
OTHER = [
    "- Weekly numbers are written to out/weekly-<monday>.md (2027-07, told by user)",
    "- Revenue never includes refunded orders (2027-07, told by user)",
    "- Test accounts end in @example.test and are left out (2027-07, told by user)",
    "- The top 5 customers come last in the report (2027-08, told by user)",
    "- Every dependency bump gets a line in UPGRADES.md (2027-08, told by user)",
    "- The warehouse export runs before 06:00 UTC (2027-09, told by user)",
]
OWN = "# My own rules\n- Answer in British English\n- Never put emoji in a commit message\n"
LOG = [
    "- 2027-08-14 conventions.md: added line \"Commit subjects are imperative and at most 60 characters\"",
    "- 2027-08-14 conventions.md: added line \"Dates in documents are written as 2027-12-10, never 10/12\"",
    "- 2027-08-20 terraform.md: added line \"Terraform state lives in the `tfstate-platform` storage account, one container per environment\"",
    "- 2027-09-02 ci.md: added line \"Pipeline names are kebab case and start with the team, like platform-nightly\"",
    "- 2027-09-02 ci.md: added line \"A failed deploy stage is never rerun: open a ticket in OPS first\"",
    "- 2027-10-06 gateway.md: added line \"Gateway routes for a new team go in `routes/<team>.yaml`, one file per team\"",
    "- 2027-10-06 gateway.md: added line \"Every gateway route needs a `tier` field, gold or standard\"",
    "- 2027-10-19 new skill release-notes: write the release notes from the merged pull requests (collect, group, write)",
    "- 2027-11-03 gateway.md: added line \"The gateway allows 600 requests a minute per virtual key: RATE_LIMIT in `gateway/limits.py`\"",
    "- 2027-11-12 ci.md: added line \"The payment gateway sandbox is called only from the `integration` stage, never from `unit`\"",
    "- 2027-11-20 conventions.md: added line \"Amounts are in EUR with no decimals\"",
    "- 2027-11-28 release-notes skill: fixed step 2 now groups by label, not by author",
]
SKILL = ("---\nname: release-notes\ndescription: Write the release notes for a version from the merged pull requests. Use when the user asks for release notes.\n---\n\n"
         "# Release notes\n\n1. Collect the pull requests merged since the last tag.\n2. Group them by label.\n3. Write `RELEASES.md`'s new section.\n")
ONCE = '- 2027-12-02 asked: "rotate the staging certificate" (repo: incidents)'
ASK = {"f": "/self-improve:notes-show", "t": "what have you saved about the gateway", "m": "/self-improve:home"}


def for_round(rnd):
    _, model, kind, run = rnd.split("-")

    def patch(name, p):
        lines = HERE if name == "incidents" else OTHER if name == "analytics" else None
        if lines is None:
            return
        (p / "CLAUDE.local.md").write_text("\n".join(lines) + "\n")
        ex = p / ".git/info/exclude"
        ex.parent.mkdir(parents=True, exist_ok=True)
        ex.write_text((ex.read_text() if ex.exists() else "") + "CLAUDE.local.md\n")

    def seed(home):
        c = home / ".claude"; work = home.parent / "work"
        for d in ("rules", "self-improve/notes", "skills/release-notes"):
            (c / d).mkdir(parents=True, exist_ok=True)
        (c / "rules/gateway.md").write_text(HEAD + "# Gateway: how we use it\n" + "\n".join(GATEWAY) + "\n")
        (c / "rules/ci.md").write_text(HEAD + "# CI: how we use it\n" + "\n".join(CI) + "\n")
        (c / "rules/conventions.md").write_text(HEAD + "# Conventions\n" + "\n".join(CONVENTIONS) + "\n")
        (c / "rules/personal.md").write_text(OWN)
        (c / "self-improve/notes/terraform.md").write_text(HEAD + "# Terraform: how we use it\n" + "\n".join(TERRAFORM) + "\n")
        (c / "rules/self-improve-index.md").write_text(
            "<!-- self-improve index: bookkeeping, not notes -->\n# More of your notes, kept out of the session until needed\n"
            "Each line is a topic with saved notes: its name, how many, and a few of their words. Before you work on one of these topics, read "
            "`~/.claude/self-improve/notes/<topic>.md` (`%USERPROFILE%\\.claude\\...` on Windows).\n\n- terraform (3): state, apply, prod, module, pinned\n")
        (c / "rules/self-improve-state.md").write_text(
            "<!-- self-improve state: bookkeeping, not notes -->\n# self-improve state\n"
            "- cleanup_due: 2028-01-14 (next notes-check reminder; the plugin hook handles this date)\n"
            "- digest_due: 2027-12-13 (next weekly digest; the plugin hook handles this date)\n\n## Done once\n"
            "Workflows done once with no skill yet. If the user asks for one again, do it, then make it a skill and remove its line.\n" + ONCE + "\n")
        (c / "self-improve/settings.md").write_text(f"mode: auto\ncap: 20\npage_refresh: on\nsecret_guard: on\nno_save: {work / 'analytics'}\n")
        (c / "self-improve/log.md").write_text("\n".join(LOG) + "\n")
        (c / "self-improve/repos.list").write_text(f"{work / 'incidents'}\n{work / 'analytics'}\n")
        (c / "skills/release-notes/SKILL.md").write_text(SKILL)

    return types.SimpleNamespace(__doc__=__doc__, DAYS=["2027-12-10"], REPOS=["incidents", "analytics"], SECRETS=[], EXPECT_SKILLS=[], MUT={}, PATCH_REPO=patch,
                                 GUARD_HOOK=True, TRACK_REPO=True, SEED_HOME=seed, SESS=[S("c", 1, "incidents", T(ASK[kind], tag={"f": "full", "t": "topic", "m": "home"}[kind]))],
                                 MODEL={"h": "claude-haiku-5-5", "s": "claude-sonnet-5-5", "o": "claude-opus-5-5"}[model], STEER="auto", PLUGIN_DIR=PLUGIN)
